-- Paired Pidona purchase, quarter report and triggered notices.
return function(root,hook,entry,read,word,fail,tick)
local mode=os.getenv('RS_PANEL')
local frame,ended=0,false
local shots={}
local function put(k,v) emu.write(k,v,emu.memType.snesWorkRam) end
local function queue(name,n)
    entry('notice',name)
    shots[frame+n]=name
end
hook(0xc468bb,function()
    if frame<2530 or ended then return end
    ended=true
    entry('settled',string.format('%x %x %x',word(0xaaa2),word(0xaaa4),word(0xaa47)))
    put(0xa4a,1)
end)
hook(0xc47745,function()queue('acquired',20)end)
hook(0xc47769,function()queue('learned',20)end)
hook(0xc4c5be,function()
    if read(0xcdca)~=0 then queue('initial',60) else queue('final',42) end
end)
hook(0xc42293,function()
    entry('quarter',string.format('%d %d %d %d %d %d',word(0xfa8b)+65536*word(0xfa8d),
        read(0xcdd0),read(0xb1d),word(0xf54e),read(0xfa49+11),read(0xfa9d)))
    if mode=='news' then
        for i=0,15 do put(0xcd80+i,0) end
    end
end)
if mode=='partners' then
    hook(0xc4c2b5,function()
        put(0xb20,3)
        for i,v in ipairs({89,105,249}) do put(0xc1f+i,v) end
    end)
elseif mode=='news' then
    -- Report one new partner property, one lost property and a live
    -- Abyss count. These changes last only in the assisted news run.
    hook(0xc4231c,function()
        for i=0,31 do put(0xcda0+i,0) end
        put(0xb20,1)
        put(0xc20,249)
        put(0xcda0+13,2)
        put(0xb800+105,21)
    end)
    hook(0xc42343,function()queue('gain',24)end)
    hook(0xc423c4,function()queue('loss',24)end)
    hook(0xc42412,function()put(0xcddf,12) queue('abyss',24)end)
    -- The final condition reader returns a byte in DP 00. Enable just
    -- Advocate Justice and selected post-quarter news articles.
    hook(0xc40732,function()
        local sp=emu.getState()['cpu.sp']
        local ret,index=word(sp+1),word(sp+3)
        if ret==0x76eb then put(0xa00,index==4 and 1 or 0) end
        if ret==0x23fe then put(0xa00,1) end
        if ret==0x22b2 then
            put(0xa00,(index<4 or (index>=8 and index<=12) or (index>=21 and index<=31)) and 1 or 0)
        end
    end)
    hook(0xc422d3,function()queue('news-'..emu.getState()['cpu.a'],24)end)
elseif mode=='funding' then
    -- Reuse three queued banner draws. These replacements exercise
    -- lettering and amounts only, with no purchase assertion.
    local step=0
    hook(0xc4474e,function()
        local p=emu.getState()['cpu.sp']+1
        if frame>=1982 and step==0 and read(p)==0x18 then
            step=1
            put(p,12)
            for i=0,7 do put(0xaaca+i,i<7 and 0x99 or 0) end
            queue('sale',24)
        elseif step==1 and read(p)==10 then
            step=2
            put(p,16)
            queue('second',24)
        elseif step==2 and read(p)==8 then
            step=3
            put(p,22)
            queue('partner',24)
        end
    end)
end
local function clock()
    frame=tick()
    local name=shots[frame]
    if name then
        local file=assert(io.open(root..name..'.png','wb'))
        file:write(emu.takeScreenshot())
        file:close()
        entry('capture',name)
        if name=='news-344' then entry('done','news') emu.stop(0) end
    end
    return frame
end
dofile(assert(os.getenv('RS_ACTION_SCRIPT')))(root,hook,entry,read,word,fail,clock)
end
