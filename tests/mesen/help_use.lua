-- Controller-only. Thomas chooses Squall in the forest, then opens the field menus.
local dir=assert(os.getenv("RS_OUT")).."/"
local t=0
local function hook(pc,fn)emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a)return r(a)+256*r(a+1)end
local log=assert(io.open(dir.."use.tsv","w"))
local function note(s)log:write(t," ",s,"\n");log:flush()end
for _,pc in ipairs({0xc237cb,0xc2384f,0xc2cc1a,0xc244db,0xc2e09c}) do
 hook(pc,function()
  note(string.format("battle %06X %02X%04X %d %d %d %d",pc,r(0x9ac),w(0x9aa),r(0x249c),r(0xf19c),w(0x2014),w(0x2094)))
 end)
end
hook(0xc542a1,function()
 note(string.format("help %d %d %d %d",r(0x3d7f),r(0x906),emu.getState()["cpu.x"],r(0x3d84)))
end)
hook(0x456379,function()note("turn")end)
hook(0x456331,function()note("cancel")end)
local keys={[13320]="select",[13440]="down",[13470]="a",[13500]="down",[13530]="down",
            [13560]="down",[13590]="down",[13620]="a",[13710]="left",[14040]="a",
            [14130]="b",[14340]="b",[14400]="b",[14460]="b",[14520]="down",
            [14550]="a",[14610]="down",[14640]="down",[14670]="down",[14730]="a",
            [14820]="a",[14910]="b",[14970]="b",[15030]="b"}
if HELP_CAST then
 keys[14610]="up"
 keys[14640]=nil
 keys[14670]=nil
end
local shots={10850,10888,11900,12020,12980,13400,13680,13730,13850,13990,
             14090,14180,14300,14495,14595,14775,14870,15090}
local data=assert(io.open(dir.."state.bin","wb"))
local function dump(mem,addr,n)
    local s={}
    for i=1,n do s[i]=string.char(emu.read(addr+i-1,mem))end
    data:write(table.concat(s))
end
dofile(assert(os.getenv("RS_OPENING")))
emu.addEventCallback(function()
 if HELP_SQUALL then
  if t<10680 then return end
 elseif t<10860 or (t>=10864 and t<13300) then return end
 local pad={a=false,b=false,select=false,down=false,left=false,up=false,right=false}
 local button=keys[t-t%30]
 if HELP_SQUALL and t<13300 then
  if t%30<4 then button=t-t%30==10860 and "left" or "a" end
 elseif t<10864 then button="left"
 elseif t>=13770 and t<13905 then button="down"
 elseif t>=13920 and t<13980 then button="up"
 elseif t%30>=4 then button=nil end
 if button then pad[button]=true;note("input "..button)end
 emu.setInput(pad,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 t=t+1
 if t>=10400 and t<=15100 then
  dump(emu.memType.snesWorkRam,0xf000,1024)
  if t<=13000 then
   dump(emu.memType.snesWorkRam,0x2000,1280)
   dump(emu.memType.snesWorkRam,0x914,2)
  elseif t>=13300 then
   data:write(string.char(r(0x906),r(0x3d7f),r(0x3d84),r(0x3d85)))
   dump(emu.memType.snesSpriteRam,0,544)
  end
 end
 for _,n in ipairs(shots)do
  if t==n then
   local f=assert(io.open(dir..n..".png","wb"));f:write(emu.takeScreenshot());f:close()
  end
 end
 if t==15100 then note("done");log:close();data:close()end
end,emu.eventType.endFrame)
