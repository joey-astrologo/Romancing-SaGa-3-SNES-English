-- Check every transition frame around the confirmation on the first hero.
return function(root,hook,entry,read,word,fail,tick)
 local index=tonumber(os.getenv('RS_CREATION'))
 local log=assert(io.open(root..'prompt.tsv','w'))
 local frame=0
 for _,pc in ipairs({0xC596FB,0xC59714,0xC5973D,0xC59740,0xC59743,0xC59760}) do
  hook(pc,function()
   log:write(string.format('%06X %d %d %d %d %d %d %d %d %d %d\n',pc,frame,emu.getState().masterClock,
          word(0xf014),word(0xf018),word(0x606),word(0x60a),word(0x60e),word(0x610),word(0x2b24),word(0x2b26)))
   log:flush()
  end)
 end
 local function observe()
  frame=tick()
  if index==0 and frame>=720 and frame<=745 then
   local f=assert(io.open(root..'step'..frame..'.png','wb'))
   f:write(emu.takeScreenshot()) f:close()
  end
  return frame
 end
 local driver=os.getenv('RS_BUSINESS'):gsub('sycamore_portrait.lua','sycamore_age.lua')
 dofile(driver)(root,hook,entry,read,word,fail,observe)
end
