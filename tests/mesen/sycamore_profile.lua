-- The old profile helper exercises all default paths, cancellation,
-- eight typed W characters and cycling both lists. Also choose None
-- from Julian's unmodified defaults to exercise the magic levels.
return function(root,hook,entry,read,word,fail,tick)
 local route=tonumber(os.getenv("RS_CREATION"))
 local last=route==9 and 1370 or route==10 and 1315 or route==12 and 775 or 745
 local frame=0
 local f=assert(io.open(root..'display.tsv','w'))
 local function stamp(tag,data)
  local s=emu.getState()
  f:write(string.format("%s %d %d %d %s\n",tag,frame,s['ppu.scanline'],s['memoryManager.hClock'],data))
  f:flush()
 end
 emu.addMemoryCallback(function(_,v)
  if frame>=last-26 and frame<=last then stamp("bright",v) end
 end,emu.callbackType.write,0x2100,0x2100,emu.cpuType.snes,emu.memType.snesMemory)
 emu.addMemoryCallback(function(_,v)
  if frame>=last-26 and frame<=last and (v&1)>0 then
   local function reg(a) return emu.read(a,emu.memType.snesMemory)+256*emu.read(a+1,emu.memType.snesMemory) end
   if reg(0x4300)==0x1801 and reg(0x4302)==0x2b28 then stamp("dma",reg(0x4305)) end
  end
 end,emu.callbackType.write,0x420b,0x420b,emu.cpuType.snes,emu.memType.snesMemory)
 local function save(name,data)
  local out=assert(io.open(root..name,"wb"))
  out:write(data) out:close()
 end
 local function step()
  frame=tick()
  if frame>=last-25 and frame<=last then
    local values={}
    for i=0,127 do values[i+1]=string.char(read(0xf000+i)) end
    save('actor'..frame..'.bin',table.concat(values))
    if route==12 or route==0 then save('step'..frame..'.png',emu.takeScreenshot()) end
  end
  return frame
 end
 if route~=12 then
  local path=os.getenv('RS_BUSINESS'):gsub('sycamore_profile.lua','sycamore_age.lua')
  dofile(path)(root,hook,entry,read,word,fail,step)
  return
 end
 emu.addEventCallback(function()
  local key
  if frame>=120 and frame<300 and frame%30<4 then key='start'
  elseif frame>=330 and frame<334 then key='a'
  elseif frame>=540 and frame<810 and frame%30<4 then
    if frame>=600 and frame<690 then key='start'
    elseif frame>=720 and frame<724 then key='up'
    else key='a' end
  end
  if key then emu.setInput({[key]=true},0) end
 end,emu.eventType.inputPolled)
 emu.addEventCallback(function()
  frame=step()
  if frame==775 then
   local raw={}
   for i=0,65535 do raw[i+1]=string.char(emu.read(i,emu.memType.snesVideoRam)) end
   save('775.vram',table.concat(raw))
   save('profile.png',emu.takeScreenshot())
  end
  if frame==850 then entry('done',frame) emu.stop(0) end
 end,emu.eventType.endFrame)
end
