-- Select the information pages and two funding methods from the same
-- assisted Pidona entrance. 'bounds' changes display loads only.
return function(root,hook,entry,read,word,fail,tick)
local mode=assert(os.getenv('RS_PANEL'))
local keys,shots={},{}
local inputs={a='a',b='b',u='up',d='down',l='left',r='right'}
local route=assert(os.getenv('RS_PANEL_KEYS'))
local start=1200
if route:sub(1,1)=='+' then
    keys={[1200]='right',[1260]='a',[1380]='right',[1500]='right',[1620]='a',[1740]='a'}
    start=1860
    route=route:sub(2)
end
for i=1,#route do
    keys[start+60*(i-1)]=inputs[route:sub(i,i)]
    shots[start+60*i]=tostring(i-1)
end
local current=0
local function count()
    current=tick()
    return current
end
if mode=='groups' then
    hook(0xc40d1c,function()
        for i=0,5 do emu.write(0xfa97+i,i==5 and 63 or 255,emu.memType.snesWorkRam) end
    end)
elseif mode=='learned' then
    -- Load all fifteen named negotiation skills through the game's own
    -- learned flag scan. Skip empty slot 5 and two numbered placeholders.
    hook(0xc40d7b,function()
        emu.write(0xfa9d,0xdf,emu.memType.snesWorkRam)
        emu.write(0xfa9e,0xff,emu.memType.snesWorkRam)
    end)
elseif mode=='bounds' then
    local function put(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
    local address,original
    local function substitute(a,v)
        if address then return fail('nested panel probe') end
        address,original=a,read(a)
        put(address,v)
    end
    local function restore()
        if address then put(address,original) address=nil end
    end
    hook(0xc47d90,function()
        put(0xfa94,read(0xfa94)-read(0xfa94)%16+5)
        for i=0,7 do put(0xf300+i,252) end
    end)
    -- The first visible rank uses the player's already drawn title.
    hook(0xc48d2c,function()
        if emu.getState()['cpu.y']==0 then substitute(0xb000,0) end
    end)
    hook(0xc48d32,restore)
    hook(0xc493a7,function()
        if current<1620 then substitute(0xcdfa+emu.getState()['cpu.x'],13) end
    end)
    hook(0xc493aa,restore)
    -- Show the widest in-game description in the first row.
    hook(0xc496a0,function()
        if emu.getState()['cpu.x']==0 then substitute(0xceca,32) end
    end)
    hook(0xc496a3,restore)
end
dofile(assert(os.getenv('RS_TRADE_SCRIPT')))(root,hook,entry,read,word,fail,count,
    {keys=keys,shots=shots,last=start+#route*60})
end
