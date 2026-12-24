-- Observe the established Skills and Spells fixtures on the same opening schedule.
local root=assert(os.getenv('RS_OUT'))..'/'
local skills=root:find('/skills/',1,true)
local nested=root:find('/forget/',1,true)
local frame=0
local start=skills and 13620 or 13680
local stride=skills and 480 or 360
local last=nested and 15100 or skills and 16930 or 15230
local log=assert(io.open(root..'drawing.tsv','w'))
local beam=assert(io.open(root..'beam.tsv','w'))
local function read(i) return emu.read(i,emu.memType.snesWorkRam) end
local function word(i) return read(i)+read(i+1)*256 end
local function save(suffix,pos,n,mem)
    local b={}
    for i=0,n-1 do b[#b+1]=string.char(emu.read(pos+i,mem)) end
    local file=assert(io.open(root..frame..suffix,'wb'))
    file:write(table.concat(b)) file:close()
end
local function watch(pc)
    if frame<13400 or frame>=last then return end
    local s=emu.getState()
    log:write(string.format('%d %06X %02X %02X %02X %02X %04X %04X %04X %04X %04X %04X %04X %04X %04X\n',
        frame,pc,read(0x3d7f),read(0x620),read(0x642),read(0x641),word(0x62),word(0x61c),
        word(0x2b24),word(0x2b26),word(0x60a),word(0x610),s['cpu.x'],s['cpu.y'],s['cpu.a']))
end
for _,pc in ipairs({0xc543bd,0xc54444,0xc54740,0xc548ce,0xc548d1,0xc54917,0xc54952,0xc5f4f1,0xc5f4f7,0xc5cba8}) do
    emu.addMemoryCallback(watch,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function(_,v)
    if frame<13400 or frame>=last then return end
    local s=emu.getState()
    beam:write(frame,' ',s['ppu.scanline'],' ',s['memoryManager.hClock'],' ',v,'\n')
end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
if nested then
    dofile(assert(os.getenv('RS_OPENING')))
    -- The established help_modes.lua Forget and Relearn path, from cold boot.
    local keys={[13320]='select',[13440]='down',[13470]='a',[13500]='down',[13530]='down',
        [13560]='down',[13590]='down',[13620]='a',[14040]='a',[14130]='down',[14310]='a',
        [14430]='down',[14520]='a',[14730]='a',[14850]='b',[14940]='b',[15030]='b'}
    for i=0,8 do keys[13740+30*i]='down' end
    emu.addEventCallback(function()
        if frame<13140 then return end
        local pad={a=false,b=false,select=false,down=false}
        local key=keys[frame-frame%30]
        if key and frame%30<4 then pad[key]=true end
        emu.setInput(pad,0)
    end,emu.eventType.inputPolled)
    local data=assert(io.open(root..'live.bin','wb'))
    local function dump(mem,pos,n)
        local b={}
        for i=0,n-1 do b[#b+1]=string.char(emu.read(pos+i,mem)) end
        data:write(table.concat(b))
    end
    emu.addEventCallback(function()
        local f=frame+1
        if f==14410 then
            assert(read(0xf238)==110 and read(0xf239)==255)
            emu.write(0xf50c,read(0xf50c)|0x40,emu.memType.snesWorkRam)
        end
        if f<13620 or f>last then return end
        dump(emu.memType.snesWorkRam,0xf000,1536)
        dump(emu.memType.snesSpriteRam,0,544)
        data:write(string.char(read(0x906),read(0x3d84),read(0x3d85),read(0x3d7f)))
        dump(emu.memType.snesVideoRam,0x7760,1664)
        dump(emu.memType.snesVideoRam,0x9800,2048)
        if f%60==10 then
            local shot=assert(io.open(root..f..'.png','wb'))
            shot:write(emu.takeScreenshot()) shot:close()
        end
        if f==last then data:close() end
    end,emu.eventType.endFrame)
else
    dofile((os.getenv('RS_OPENING'):gsub('opening.lua$',skills and 'skill_linden.lua' or 'wind_dart.lua')))
end
emu.addEventCallback(function()
    frame=frame+1
    local dt=frame-start
    if not nested and dt>=0 and frame<last then
        local t=dt%stride
        if t<=29 or t==40 or t==116 or t==180 or t==250 or t==310 or t==390 then
            save('.vram',0,65536,emu.memType.snesVideoRam)
            save('.party',0xf000,1280,emu.memType.snesWorkRam)
        end
    end
    if frame==last then log:close() beam:close() end
end,emu.eventType.endFrame)
