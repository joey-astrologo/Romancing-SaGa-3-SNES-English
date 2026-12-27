-- Display extremes on the same Pidona route. Restore the actual packed
-- balances as soon as the renderer returns, before the next auction update.
return function(root,hook,entry,read,word,fail,tick)
local function put(a,b) emu.write(a,b,emu.memType.snesWorkRam) end
local address,old,day
local function packed(a,s)
    if address then return fail('nested amount probe') end
    address,old=a,{}
    for i=0,6 do
        old[i]=read(a+i)
        put(a+i,tonumber(s:sub(13-2*i,14-2*i),16))
    end
end
local function restore()
    if not address then return end
    for i=0,6 do put(address+i,old[i]) end
    address=nil
end
hook(0xc47352,function()
    local x=emu.getState()['cpu.x']
    if x==0xaa43 then packed(x+4,'99999999999999')
    elseif x==0xaa9e then packed(x+4,'01234567890123')
    else return fail('unknown bid buffer') end
end)
hook(0xc473e8,restore)
hook(0xc447a0,function()
    day=read(0xa4d)
    put(0xa4d,99)
end)
hook(0xc447c6,function()
    if day then put(0xa4d,day) day=nil end
end)
-- The first four board amounts are right aligned. Modify both the
-- measurement and paint passes after the SFC has converted the amount.
local board={'00000000000999','00000000001000','00000000010000','12345678901234'}
local pass=0
hook(0xc43c9a,function()
    local cpu=emu.getState()
    if pass>=8 or cpu['cpu.x']~=0xa00 or cpu['cpu.a']%256~=8 then return end
    local caller=word(cpu['cpu.sp']+3)
    if caller==0x3dc2 or word(cpu['cpu.sp']+1)==0x3da7 then
        packed(0xa00,board[1+pass//2])
        pass=pass+1
    end
end)
hook(0xc43d09,restore)
local function stopAfterBid()
    local frame=tick()
    if frame==1921 then
        if address or day or pass~=8 then return fail('amount probe') end
        entry('done','limits')
        emu.stop(0)
    end
    return frame
end
dofile(assert(os.getenv('RS_TRADE_SCRIPT')))(root,hook,entry,read,word,fail,stopAfterBid)
end
