-- Fill the three standard Defend panels with observed action/actor pairs.
local path=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","dogwood_sylvan.lua")
local f=assert(io.open(path,"rb"))
local script=f:read("*all")
f:close()
local arg=assert(io.open(assert(os.getenv("RS_OUT")).."/../case.txt","rb"))
local which=arg:read("*all")
arg:close()
local cases={
    match="{{0x34cc,0x15b5},{0x34cc,0x15a6},{0x2cd4,0x1579}}",
    bow="{{0x34cc,0x1597},{0x34cc,0x15b5},{0x2cd4,0x154c}}",
    knee="{{0x34cc,0x15a6},{0x34cc,0x1597},{0x2860,0x155b}}",
    legacy="{{0x34cc,0x15a6},{0x34cc,0x1597},{0x2cd4,0x156a}}"
}
local text,n=script:gsub("local names=[^\n]+","local names="..assert(cases[which]))
assert(n==1)
-- The third draw belongs to a party member. Restore the observed source
-- during right alignment, after the routine determines the actual side.
local alignment=[[
local prior=nil
hook(0xc2cc85,function()
    assert(index==3 and not prior)
    prior={w(0x9aa),w(0x99e)}
    put(0x9aa,names[index][1])
    put(0x99e,names[index][2])
end)
hook(0xc2cc9b,function()
    if prior then
        put(0x9aa,prior[1])
        put(0x99e,prior[2])
        prior=nil
    end
end)
]]
text=text:gsub("local recorder=",function()return alignment.."\nlocal recorder="end)
assert(load(text))()
