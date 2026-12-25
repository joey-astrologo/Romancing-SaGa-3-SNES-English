-- Reuse the Defend fixture. Replace the three render arguments only.
local path=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","dogwood_sylvan.lua")
local f=assert(io.open(path,"rb"))
local script=f:read("*all")
f:close()
local text,n=script:gsub("local names=[^\n]+","local names={{0x3350,0x1597},{0x34cc,0x15a6},{0x3c92,0x1588}}")
assert(n==1)
assert(load(text))()
