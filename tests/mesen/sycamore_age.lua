-- Observe the established setup paths without changing controller inputs.
return function(root,hook,entry,read,word,fail,tick)
 local route=tonumber(os.getenv("RS_CREATION"))
 local frame=0
 local clocks=assert(io.open(root.."reader.tsv","w"))
 local shots={[580]=true,[680]=true,[716]=true,[745]=true}
 if route==9 then shots={[1280]=true,[1340]=true,[1370]=true} end
 if route==10 then shots={[680]=true,[890]=true,[1190]=true,[1220]=true,[1280]=true,[1315]=true} end
 for _,pc in ipairs({0xc58ac7,0xc58ad0,0xc590cc,0xc590d4,0xc59190,0xc59198,0xc591dd,0xc593a8}) do
  hook(pc,function()
    clocks:write(string.format('%d %06X %d %04X %04X %04X %04X %04X %04X %04X %04X\n',
      frame,pc,emu.getState().masterClock,word(0x606),word(0x608),word(0x60a),word(0x60c),
      word(0x60e),word(0x610),word(0x2b24),word(0x2b26)))
    clocks:flush()
  end)
 end
 local function save(name,buf)
    local f=assert(io.open(root..name,"wb"))
    f:write(buf) f:close()
 end
 local function dump(name,mem,pos,size)
    local d={}
    for i=0,size-1 do d[i+1]=string.char(emu.read(pos+i,mem)) end
    save(name,table.concat(d))
 end
 local function step()
  frame=tick()
  if shots[frame] then
    dump(frame..'.vram',emu.memType.snesVideoRam,0,65536)
    dump(frame..'.party',emu.memType.snesWorkRam,0xf000,1280)
    if frame==580 then save("keyboard.png",emu.takeScreenshot()) end
  end
  return frame
 end
 if route==9 then
   -- Deletion converts the default to English. Remove all five letters.
   local keys={[540]="a",[570]="down",[1260]="start",[1290]="start",[1320]="a",[1350]="a"}
   for f=600,720,30 do keys[f]="b" end
   for i,key in ipairs({"right","right","down","down","down","down"}) do keys[720+30*i]=key end
   for f=930,1170,30 do keys[f]="a" end
   emu.addEventCallback(function()
     local key=keys[frame-frame%30]
     if frame>=120 and frame<300 then key="start"
     elseif frame==300 then key="down"
     elseif frame==330 then key="a" end
     if key and frame%30<4 then emu.setInput({[key]=true},0) end
   end,emu.eventType.inputPolled)
   emu.addEventCallback(function()
     frame=step()
     local shot=({[1280]="stars",[1340]="weapons",[1370]="profile"})[frame]
     if shot then
       save(shot..".png",emu.takeScreenshot())
       save(shot..".bin",string.char(read(0xf000),read(0x3d85),read(0x3d86)))
     end
     if frame==1430 then entry('done',frame) emu.stop(0) end
   end,emu.eventType.endFrame)
   return
 end
 local driver=os.getenv('RS_GROVE')
 if route==10 then driver=driver:gsub('creation_grove.lua','creation_grove_cycle.lua') end
 dofile(driver)(root,hook,entry,read,word,fail,step)
end
