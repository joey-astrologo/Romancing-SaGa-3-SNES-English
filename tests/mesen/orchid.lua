-- Isolate the C2:CC1A speech draw. A real battle provides the caller and stack.
local dir=assert(os.getenv("RS_OUT")).."/"
local tag=assert(dir:match("/([a-z]+)/$"))
local rows={snake={0x2b8a,0x155b,0x130f,10},slash={0x286a,0x154c,0x0712,7},
            moon={0x28ec,0x153d,0x0d12,7},alarm={0x2bd0,0x155b,0x1310,9},speed={0x2b6c,0x154c,0x070e,11}}
local row=assert(rows[tag:gsub("actor$",""):gsub("origin$",""):gsub("width$",""):gsub("bank$","")])
local t=10400
local ram=emu.memType.snesWorkRam
local function r(a)return emu.read(a,ram)end
local function w(a)return r(a)+256*r(a+1)end
local function word(a,v)
    emu.write(a,v%256,ram)
    emu.write(a+1,v//256,ram)
end
local function hook(pc,f)emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
local function save(name)
    local buf={}
    for i=0x8000,0xafff do buf[#buf+1]=string.char(r(i))end
    local f=assert(io.open(dir..name..".bin","wb"))
    f:write(table.concat(buf))
    f:close()
end
hook(0xff00,function()
    local f=assert(io.open(dir.."../start.mss","rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
end)
local log=assert(io.open(dir.."speech.tsv","w"))
local active=false
for _,pc in ipairs({0xc2cc1a,0x5ef900,0x5edea0,0xd9e546,0xc2cc1e,0x5ef9c0,0x5edf10,0x5edf80,0xc2cc37,0xc2cc3b}) do
    hook(pc,function()
        if pc==0xc2cc1a and not active then
            word(0x9aa,row[1])
            word(0x99e,tag:match("actor$") and 0x153d or row[2])
            word(0x97e,row[3]+(tag:match("origin$") and 1 or 0))
            word(0x980,row[4]+(tag:match("width$") and 1 or 0))
            if tag:match("bank$") then
                for j=0,9 do emu.write(0x10000+row[1]+j,emu.read(0xfd0000+row[1]+j,emu.memType.snesMemory),ram)end
                emu.write(0x9ac,0x7f,ram)
            else
                emu.write(0x9ac,0xfd,ram)
            end
            save("before")
            active=true
        end
        if active then
            local s=emu.getState()
            log:write(string.format("%d %06X %02X%04X %04X %04X %04X %04X %04X %04X %04X %d %d %02X\n",
                t,pc,r(0x9ac),w(0x9aa),w(0x97e),w(0x980),w(0x99e),
                s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"],s.masterClock,s["ppu.scanline"],r(0x91e)))
            log:flush()
            -- The non-FD test is deliberately outside the native speech
            -- format. Verify the rejected draw only up to its fallback.
            if pc==0xc2cc3b or (pc==0xd9e546 and tag:match("bank$")) then
                save("after")
                active=false
                log:close()
                emu.stop(0)
            end
        end
    end)
end
emu.addEventCallback(function()
    local pad={a=false,left=false,b=false,up=false,down=false,right=false}
    if t%30<4 and t-t%30~=10590 or t>=10598 and t<10602 then
        pad[t-t%30==10560 and "left" or "a"]=true
    end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if t>=11900 then emu.stop(1) end
end,emu.eventType.endFrame)
