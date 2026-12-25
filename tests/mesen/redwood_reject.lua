-- Two wrong actors on the new title sources and the existing Kick reader.
local path=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","dogwood_sylvan.lua")
local f=assert(io.open(path,"rb"))
local script=f:read("*all")
f:close()
local text,n=script:gsub("local names=[^\n]+","local names={{0x3350,0x15a6},{0x35b2,0x1597},{0x3c92,0x1597}}")
assert(n==1)
assert(load(text))()
