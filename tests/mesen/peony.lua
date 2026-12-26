-- One controlled command draw. Use the same pre-battle state on both images.
local dir=assert(os.getenv("RS_OUT")).."/"
local opts=assert(io.open(dir.."../cases.tsv","r"))
local target=dir:match("/([a-z]+)/*$")
local row
for line in opts:lines() do
    if line:match("^%a+")==target then
        row={}
        for code in line:gmatch("%s(%x+)") do table.insert(row,tonumber(code,16)) end
    end
end
opts:close()
assert(row and #row==7)
local ram=emu.memType.snesWorkRam
local function r(a)return emu.read(a,ram)end
local function w(a)return r(a)+256*r(a+1)end
local function word(a,v)
    emu.write(a,v%256,ram)
    emu.write(a+1,v//256,ram)
end
local function hook(pc,f)emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
local file=assert(io.open(dir.."draw.tsv","w"))
local tick=10400
local active=false
local paid=false
hook(0xff00,function()
    local saved=assert(io.open(dir.."../start.mss","rb"))
    emu.loadSavestate(saved:read("*all"))
    saved:close()
end)
local function save(id)
    local bytes={}
    for i=0x8a00,0x9dff do bytes[#bytes+1]=string.char(r(i))end
    local f=assert(io.open(dir..id..".bin","wb"))
    f:write(table.concat(bytes))
    f:close()
end
for _,pc in ipairs({0xc2380f,0xc23813,0xc23817,0x688600,0x688678,0xfeaada})do
    hook(pc,function()
        if pc==0xc2380f and not active then
            -- Keep a valid, identical name for the rejected source-bank test.
            if row[7]==0x7f then
                for i=0,row[5]-1 do
                    local v=emu.read(0xfd0000+row[1]+i,emu.memType.snesMemory)
                    emu.write(0x10000+row[1]+i,v,ram)
                end
            end
            word(0x9aa,row[1])
            word(0x99e,row[2])
            word(0x97e,row[3])
            word(0x980,row[4])
            emu.write(0x94b,row[5],ram)
            word(0xd51b,row[6])
            emu.write(0x9ac,row[7],ram)
            emu.write(0x92a,(row[3]-0x404)//512,ram)
            save("before")
            active=true
        end
        if active then
            local s=emu.getState()
            if pc~=0x688678 or not paid then
                file:write(string.format("%d %06X %02X%04X %04X %04X %04X %02X %02X %04X %04X %04X %04X %d %d %04X\n",
                    tick,pc,r(0x9ac),w(0x9aa),w(0x97e),w(0x980),w(0x99e),r(0x92a),r(0x94b),
                    s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"],s.masterClock,s["ppu.scanline"],w(0x964)))
                file:flush()
                if pc==0x688678 then paid=true end
            end
            -- The artificial bank is valid only for this single draw.
            -- Stop at the return before the FD-only postprocessor.
            if pc==0xc23817 or (row[7]~=0xfd and pc==0xc23813) then
                save("after")
                file:close()
                active=false
                emu.stop(0)
            end
        end
    end)
end
emu.addEventCallback(function()if tick%30<4 then emu.setInput({a=true},0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    tick=tick+1
    if tick>=10600 then emu.stop(1)end
end,emu.eventType.endFrame)
