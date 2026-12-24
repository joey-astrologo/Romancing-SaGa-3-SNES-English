-- Two cold boots. The first cycle and original lists use controller input only.
local root=assert(os.getenv('RS_OUT'))..'/'
local skills=root:find('/skills/',1,true)
local wide=root:find('/wide/',1,true)
local frame=0
local start=skills and 13470 or 13500
local last=skills and 15010 or 16450
local keys={[13320]='select',[13440]='down',[start]='a'}
if not skills then keys[13470]='down' end
for i=1,(skills and 10 or 9) do keys[start+90*i]='down' end
local pages=skills and {14460} or {14400,14760,15120,15480,15840}
for _,f in ipairs(pages) do
    keys[f]='a'
    keys[f+270]='b'
end
if skills then
    keys[14550]='left'
    keys[14640]='b'
    keys[14820]='b'
    keys[14910]='b'
else
    keys[16200]='b'
    keys[16290]='b'
end
local states=assert(io.open(root..'states.tsv','w'))
local beam=assert(io.open(root..'beam.tsv','w'))
local draw=assert(io.open(root..'draw.tsv','w'))
local ram=emu.memType.snesWorkRam
local function read(pos) return emu.read(pos,ram) end
local function word(pos) return read(pos)+256*read(pos+1) end
local function save(name,data)
    local file=assert(io.open(root..frame..name,'wb'))
    file:write(data) file:close()
end
local function bytes(pos,n,mem)
    local b={}
    for j=1,n do b[j]=string.char(emu.read(pos+j-1,mem)) end
    return table.concat(b)
end
emu.addMemoryCallback(function(_,v)
    if frame>=13438 and frame<last then
        local s=emu.getState()
        beam:write(string.format('%d %d %d %d\n',frame,s['ppu.scanline'],s['memoryManager.hClock'],v))
    end
end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
for _,pc in ipairs({0xc53c02,0xc53c09,0xc53c72,0xc53c79,0xc52e45,0xc52e70,0x5df95a,
                   0xc5537b,0xc553b4,0xc55413,0xc5472f,0x5dfc00,0x5dfcb0,0xc548d1}) do
    emu.addMemoryCallback(function()
        if frame>=13438 and frame<last then
            draw:write(string.format('%d %06X %02X %02X %02X %04X %04X %04X %04X\n',frame,pc,
                read(0x6d6),read(0x6d7),read(0x3d7f),word(0x2b24),word(0x2b26),word(0x3728),word(0x372a)))
        end
    end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(assert(os.getenv('RS_OPENING')))
emu.addEventCallback(function()
    if frame<13140 then return end
    local pad={a=false,b=false,select=false,down=false,left=false}
    local key=keys[frame-frame%30]
    if key and frame%30<4 then pad[key]=true end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
local initial
emu.addEventCallback(function()
    frame=frame+1
    if frame<13430 or frame>last then return end
    if wide and frame==13430 then
        assert(read(0xf319)==6)
        for i=0,5 do
            local p=0xf000+128*i
            for j,value in ipairs({0,9,10,50,99}) do emu.write(p+36+j,value,ram) end
            if i==0 then
                -- Isolated display boundaries on Julian. Keep the other actors' points.
                for j,v in ipairs({231,3,1,99,2,100,255,255}) do emu.write(p+21+j,v,ram) end
                emu.write(p+42,10,ram)
                emu.write(p+46,50,ram)
            end
        end
    end
    if not skills then
        if frame==14380 then
            initial=bytes(0xf180,128,ram)
            assert(read(0xf1ad)==2 and bytes(0xf1bf,8,ram)==string.rep('\xff',8))
        end
        for i=2,5 do
            if frame==pages[i]-20 then
                if wide then
                    -- Add the actual 3 and 18 cost rows alongside the starter icons.
                    emu.write(0xf1bf,i==5 and 255 or 171,ram)
                    emu.write(0xf1c0,i==5 and 255 or 176,ram)
                end
                for j=0,5 do
                    local n=initial:byte(43+j)
                    if i<5 then
                        -- Two distinct starters per page. These are test data only.
                        n=(j==i-2 or j==4+i%2) and 2 or 0
                    end
                    emu.write(0xf1aa+j,n,ram)
                end
            end
        end
    end
    states:write(string.format('%d %04X %04X %04X %04X %04X %02X %02X %02X %02X\n',frame,
        word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),
        read(0x6d6),read(0x6d7),read(0x3d41),read(0x3d7f)))
    local dt=frame-start
    local snap=(dt>=0 and frame<pages[1] and (dt%90<=16 or dt%90==60))
    local shot=(dt>=0 and frame<pages[1] and dt%90==60)
    for _,f in ipairs(pages) do
        local t=frame-f
        if t>=0 and (t<20 or t==60 or t==120 or t==210 or (t>=270 and t<=286) or t==330) then snap=true end
        if t==60 or t==120 or t==330 then shot=true end
    end
    if frame==last-1 then snap=true shot=true end
    if snap then
        save('.party',bytes(0xf000,1280,ram))
        save('.vram',bytes(0,65536,emu.memType.snesVideoRam))
        save('.oam',bytes(0,544,emu.memType.snesSpriteRam))
    end
    if shot then save('.png',emu.takeScreenshot()) end
    if frame==last then states:close() beam:close() draw:close() end
end,emu.eventType.endFrame)
