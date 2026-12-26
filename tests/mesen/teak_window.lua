return function(root,hook,entry,read,word,fail,tick)
local frame=0
local function dump(n,m,k)
 local a={}
 for i=0,n-1 do a[i+1]=string.char(emu.read(i,m)) end
 local f=assert(io.open(root..frame..'-'..k..'.bin','wb'))
 f:write(table.concat(a))
 f:close()
end
local function step()
 frame=tick()
 if frame==1200 or frame==1260 then
   dump(65536,emu.memType.snesVideoRam,'vram')
   dump(131072,emu.memType.snesWorkRam,'ram')
 end
 return frame
end
dofile(assert(os.getenv('RS_TRADE_SCRIPT')))(root,hook,entry,read,word,fail,step)
end
