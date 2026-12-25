-- Probe Lobo and Faye unchanged under /native/. Otherwise, on Lobo’s render
-- use the source and geometry from Monika's first enemy.
local root=assert(os.getenv("RS_OUT")).."/"
local file=assert(io.open(root.."actors.tsv","w"))
local ram=emu.memType.snesWorkRam
local function w(a)return emu.read(a,ram)+256*emu.read(a+1,ram)end
local function put(a,value)
 emu.write(a,value%256,ram)
 emu.write(a+1,value//256,ram)
end
local function save(name,address,count)
 local buf={}
 for i=1,count do buf[i]=string.char(emu.read(address+i-1,ram)) end
 local f=assert(io.open(root..name,"wb"))
 f:write(table.concat(buf)) f:close()
end
local serial=0
local saved=nil
local function sample(pc)
 if pc==0xc2c9d2 then
  serial=serial+1
  if serial==1 and not root:find("/native/") then
   saved={w(0x9aa),w(0x97e),w(0x980),w(0x99e),w(0x97a),w(0x97c)}
   put(0x9aa,0x1178) put(0x97a,0x1504) put(0x97c,0x020d) put(0x980,8) put(0x99e,0x1597)
  end
 end
 local s=emu.getState()
 local key=string.format("%d-%06X",serial,pc)
 file:write(string.format("%s %04X %04X %04X %04X %04X %04X %04X %04X %04X %02X %d %d\n",
    key,w(0x9aa),w(0x97e),w(0x980),w(0x99e),w(0x972),s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"],s["cpu.ps"],s.masterClock,s["ppu.scanline"]))
 file:flush()
 save(key..".bin",0x8200,0x3800)
 save(key..".dp",0x900,256)
 if pc==0xc2c9e6 and saved then
  put(0x9aa,saved[1]) put(0x97e,saved[2]) put(0x980,saved[3]) put(0x99e,saved[4])
  put(0x97a,saved[5]) put(0x97c,saved[6])
  saved=nil
 end
end
for _,pc in ipairs({0xc2c9d2,0xc2c9e2,0xc2c9e6})do
 emu.addMemoryCallback(sample,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","battle_shortcuts.lua"))
