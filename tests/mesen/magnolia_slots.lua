-- Ordinary Julian None start or assisted spell rows from each ordinary opening.
local dir=assert(os.getenv("RS_OUT")).."/"
local mode=dir:match("/([^/]+)/$")
local cold=mode=="none"
local julian=cold or mode=="julian38"
local t=cold and 0 or julian and 9650 or 10400
local action=julian and 9720 or mode:find("sarah") and 10470 or 10560
local advance=cold and 38 or tonumber(mode:match("(%d+)$"))
local ram=emu.memType.snesWorkRam
local function r(a)return emu.read(a,ram)end
local function w(a)return r(a)+256*r(a+1)end
local function dump(a,n)
    local bytes={}
    for i=1,n do bytes[i]=string.char(r(a+i-1)) end
    return table.concat(bytes)
end
local function save(key,data)
    local f=assert(io.open(dir..key,"wb"));f:write(data);f:close()
end
local log=assert(io.open(dir.."spell.tsv","w"))
local function note(s)log:write(t," ",s,"\n");log:flush()end
local function hook(pc,f)
    emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
if cold then
    dofile(assert(os.getenv("RS_OPENING")))
    hook(0xff07,function()
        if t==9650 then save("start.mss",emu.createSavestate())end
    end)
else
hook(0xff00,function()
    local f=assert(io.open(dir.."../start.mss","rb"))
    emu.loadSavestate(f:read("*all"));f:close()
    save("before.bin",dump(0x2000,0x500))
    if mode:find("sarah") then
        emu.write(0x2458,0x10,ram)
        emu.write(0x241c,6,ram)
        emu.write(0x241d,6,ram)
    elseif mode:find("wind")then
        emu.write(0x24d8,0x90,ram)
    elseif mode:find("life")then
        emu.write(0x24bf,0xc0,ram)
    end
    if mode:find("bulk")then
        for _,a in ipairs({0x2014,0x2016,0x2094,0x2096})do emu.write(a,231,ram);emu.write(a+1,3,ram) end
    end
    save("after.bin",dump(0x2000,0x500))
end)
end
local draw=julian and 11224 or mode:find("sarah")and 11270 or mode:find("wind")and 11560 or mode:find("life")and 11430 or 11181
for _,pc in ipairs({0xfed687,0xfed6bf,0xc2384f,0xc23853,0xc2380f,0xc23817,0xc2cbff,0xc2cc03,0xc2cc1a,0xc2cc1e,0xc2cc32,0xc2cc37,0xc2e09c})do
    hook(pc,function()
        note(string.format("%06X %02X%04X %04X %04X %04X %04X %04X %02X %02X %02X %02X %02X %02X %04X %04X %d",
            pc,r(0x9ac),w(0x9aa),w(0x97e),w(0x980),w(0x99e),w(0x1672),w(0x9b8),
            r(0x14e1),r(0x14e2),r(0x14e3),julian and r(0x231c) or r(0x241c),r(0x249c),r(0x94b),
            w(0x2014),w(0x2094),emu.getState().masterClock))
        if (pc==0xc23817 or pc==0xc2380f) and t>=action+10 and t<action+30 or
           (pc==0xc2cc1a or pc==0xc2cc1e or pc==0xc2cc37) and t>=draw-2 and t<=draw+2 then
            save(string.format("%06X.bin",pc),dump(0x8000,0x3000))
        end
    end)
end
emu.addEventCallback(function()
    if cold and t<action then
        if t>=720 and t<724 then emu.setInput({a=false,up=true},0)end
        return
    end
    local pad={a=false,left=false,b=false,up=false,down=false,right=false}
    if t>=action and t<action+4 then pad.left=true
    elseif advance then pad.a=t>=action+advance and t<action+advance+4 or t%30<4 and (t<action or t>=action+60)
    elseif t>=action+38 and t<action+42 then pad.down=true
    elseif (t<action or t>=action+60)and t%30<4 then pad.a=true end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
local light=assert(io.open(dir.."light.tsv","w"))
local function brightness(a,value)
    if t<action-30 or t>draw+28 then return end
    local s=emu.getState()
    light:write(string.format("%d %06X %02X %d %d %d\n",t,a,value,s["ppu.scanline"],
        s["memoryManager.hClock"],s["ppu.forcedBlank"] and 1 or 0))
end
for _,bank in ipairs({0,0x80}) do
    local a=bank*65536+0x2100
    emu.addMemoryCallback(brightness,emu.callbackType.write,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
-- Sample the hardware layer instead of inferring scanout from an
-- asynchronously presented end-frame PNG.
local layer=assert(io.open(dir.."layer.bin","wb"))
local state=assert(io.open(dir.."layer.tsv","w"))
local function video(space,start,length)
    local b={}
    for j=1,length do b[j]=string.char(emu.read(start+j-1,space)) end
    layer:write(table.concat(b))
end
local function panel()
    local s=emu.getState()
    state:write(string.format("%d %d %d %d %d %d %d %d %d\n",t,s["ppu.bgMode"],s["ppu.mainScreenLayers"],
        s["ppu.subScreenLayers"],s["ppu.forcedBlank"] and 1 or 0,s["ppu.layers[2].chrAddress"],
        s["ppu.layers[2].tilemapAddress"],s["ppu.layers[2].hscroll"],s["ppu.layers[2].vscroll"]))
    video(emu.memType.snesVideoRam,0x3000,0x5000)
    video(emu.memType.snesSpriteRam,0,544)
    video(emu.memType.snesCgRam,0,512)
end
local frames=assert(io.open(dir.."frames.bin","wb"))
emu.addEventCallback(function()
    t=t+1
    if cold and t==795 then note(string.format("weapon %d",r(0xf309))) end
    if t>(julian and 9650 or 10400)then frames:write(dump(0x2000,0x500),dump(0x914,2),dump(0xf000,1024))end
    if t>=action+10 and t<=action+37 or t>=draw and t<=draw+18 then panel() end
    if t==action+37 then save("command.png",emu.takeScreenshot())end
    if t==action+59 then save("second.png",emu.takeScreenshot())end
    if t==draw+18 then save("speech.png",emu.takeScreenshot())end
    if t==12600 then
        log:close();frames:close();light:close();state:close();layer:close();emu.stop(0)
    end
end,emu.eventType.endFrame)
