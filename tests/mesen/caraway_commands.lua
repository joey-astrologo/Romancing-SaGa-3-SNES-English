-- Controlled draw calls at the first command. The full routes use unedited inputs.
local dir=assert(os.getenv("RS_OUT")).."/"
local name=assert(dir:match("/([a-z]+)/$"))
local cases={cycle={0x04a0,0,7},long={0x04a0,0,7},id={0x2ce8,1,7},shadow={0x2cd4,2,7},knee={0x2860,2,4},fifth={0x2860,4,5},fourth={0x2860,3,5},upper={0x2cd4,1,7},
    stock={},wide={0x0498,0,7},other={0x2ce8,2,7},narrow={0x2ce8,1,4},wrong={0x2860,1,5},
    invalid={0x2ce8,1,7,8},shift={0x2ce8,1,7,10,2}}
-- Later orders observed in the snow pass and on the way to Loanne.
cases.smallslice={0x2874,2,5}
cases.smallweave={0x2cd4,1,5}
cases.axe={0x29f0,1,5}
cases.offset={0x2874,2,5,10,1}
cases.length={0x2cd4,1,5,8}
cases.weave={0x2cd4,1,5}
cases.lower={0x2cd4,2,5}
cases.uppervolley={0x2cde,1,5}
cases.volley={0x2cde,2,5}
cases.widevolley={0x2cde,2,7}
cases.lastid={0x2ce8,3,7}
cases.slice={0x2874,2,5}
cases.art={0x286a,3,5}
cases.moon={0x28ec,4,5}
cases.firstart={0x286a,2,5}
cases.firstmoon={0x28ec,3,5}
cases.early={0x2874,2,3}
cases.swap={0x9a0e,0,3}
cases.late={0x2dc4,1,4}
cases.fourbow={0x2cd4,1,4}
cases.wrongbow={0x2cde,3,5}
cases.wrongweave={0x2cd4,1,5,10,2}
cases.wrongvolley={0x2cde,1,5,8}
cases.repeatweave=cases.lower
cases.repeatupper=cases.uppervolley
cases.repeatwidth={0x2cde,1,4}
cases.repeatorigin={0x2cd4,1,5,10,2}
cases.repeatlength={0x2cde,1,5,8}
cases.repeatrow={0x2cd4,3,5}
cases.repeatvolley=cases.volley
cases.widemagic={0x2fb8,1,4}
cases.skillmagic={0x2f40,2,5}
local row=assert(cases[name])
local t=10400
local ram=emu.memType.snesWorkRam
local function r(a)return emu.read(a,ram)end
local function w(a)return r(a)+256*r(a+1)end
local function word(a,v)
    emu.write(a,v%256,ram)
    emu.write(a+1,v//256,ram)
end
local function hook(pc,f)emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
local file=assert(io.open(dir.."draw.tsv","w"))
local function log(pc)
    local s=emu.getState()
    file:write(string.format("%d %06X %02X%04X %04X %04X %04X %02X %02X %04X %04X %04X %04X %d %d %04X\n",
        t,pc,r(0x9ac),w(0x9aa),w(0x97e),w(0x980),w(0x99e),r(0x92a),r(0x94b),
        s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"],s.masterClock,s["ppu.scanline"],w(0x964)))
    file:flush()
end
hook(0xff00,function()
    local f=assert(io.open(dir.."../start.mss","rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
end)
local active=false
local function save(id)
    local bytes={}
    for i=0x8a00,0x9dff do bytes[#bytes+1]=string.char(r(i))end
    local f=assert(io.open(dir..id..".bin","wb"))
    f:write(table.concat(bytes))
    f:close()
end
for _,pc in ipairs({0xc2380f,0xc23813,0xc23817,0x5ba3ef,0x5bf500,0x6a9000,0xfeaada,0xffe146})do
    hook(pc,function()
        if pc==0xc2380f and not active then
            if name=="smallslice" then emu.write(0x14a5,3,ram) end
            if name=="smallweave" then emu.write(0x14a5,2,ram) end
            if name:match("^repeat") then emu.write(0x900,0,ram) end
            if name=="cycle" then emu.write(0x900,10,ram) end
            if row[1] then
                word(0x9aa,row[1])
                word(0x97e,0x0404+row[2]*512)
                word(0x980,row[3])
                emu.write(0x92a,row[5]or row[2],ram)
                emu.write(0x94b,row[4]or (row[2]==0 and 8 or 10),ram)
            end
            active=true
            save("before")
        end
        if active then
            log(pc)
            if pc==0xc23817 then
                save("after")
                file:close()
                active=false
                emu.stop(0)
            end
        end
    end)
end
emu.addEventCallback(function()if t%30<4 then emu.setInput({a=true},0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if t>=10600 then emu.stop(1)end
end,emu.eventType.endFrame)
