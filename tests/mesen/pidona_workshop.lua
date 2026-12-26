-- Exercise direct names without changing any of the code under test.
local f=assert(io.open(os.getenv("RS_OUT").."/name.tsv","w"))
local function hook(pc,fn)
  emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function put(a,x)
  emu.write(a,x%256,emu.memType.snesWorkRam)
end
local function word(a,x)
  put(a,x)
  put(a+1,x//256)
end
local cases={
    {0x55,0x505,0xbfcf,0xcc4a},
    {0x55,0x505,0xcc1c,0xcc4a},
    {0x55,0x506,0xbbfc,0xbc29},
    {0x55,0xb59,0x52f8,0x5b6f,true},
    {0x55,0x636,0xdc50,0xea2f},
    {0x55,0x505,0xbfcf,0xcc49},
    {0x55,0x506,0xbbfd,0xbc29},
    {0x55,0x505,0xbfcf,0xcc4a,false,true},
    {0x54,0x505,0xbfcf,0xcc4a},
    {0x55,0xb59,0x52f7,0x5b6f,true}
}
local index,pending,entered=0,false,false
hook(0xc01c20,function()
  assert(not pending)
  if index==#cases*3 then
    f:close()
    emu.stop(0)
    return
  end
  local v=cases[index//3+1]
  put(0x77,1)
  word(0xd51b,v[2])
  word(0xd51d,v[3])
  put(0xd51f,v[1])
  word(0xd520,v[4])
  word(0x78,0xd56e+index%3)
  word(0x7b,v[5] and 0xd571 or 0xd570)
  word(0xd56d,v[5] and 0xa99b or 0xe59a)
  word(0xd56f,v[5] and 0xd9e5 or v[6] and 0xaa or 0xa8)
  entered=false
  pending=true
end)
hook(0x55d180,function() assert(pending and not entered) entered=true end)
local function finish(hit)
  assert(pending)
  local s=emu.getState()
  local pixels=""
  for i=0,63 do
    pixels=pixels..string.format("%02x",emu.read(0xd33f+i,emu.memType.snesWorkRam))
  end
  f:write(index,"\t",entered and 1 or 0,"\t",hit and 1 or 0,"\t",s["cpu.sp"],"\t",s["cpu.ps"],"\t",s["cpu.x"],"\t",s["cpu.y"],"\t",hit and pixels or "-", "\n")
  pending=false
  index=index+1
end
hook(0xfa5b90,function() finish(false) end)
hook(0xfa5cac,function() finish(true) end)
