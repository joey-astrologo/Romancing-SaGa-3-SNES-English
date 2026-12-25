-- Substitute only a source and an actor number during the native name draw.
local path=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","dogwood_sylvan.lua")
local f=assert(io.open(path,"rb"))
local script=f:read("*all")
f:close()
local arg=assert(io.open(assert(os.getenv("RS_OUT")).."/../case.txt","rb"))
local which=arg:read("*all")
arg:close()
local cases={
    match="{{0x3738,0x1597},{0x3738,0x15a6},{0x3260,0x15a6}}",
    edge="{{0x3260,0x15b5},{0x3260,0x1597},{0x3738,0x15b5}}",
    reject="{{0x3260,0x1588},{0x3c92,0x1588},{0x3738,0x1588}}"
}
local text,n=script:gsub("local names=[^\n]+","local names="..assert(cases[which]))
assert(n==1)
assert(load(text))()
