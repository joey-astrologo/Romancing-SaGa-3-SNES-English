-- Apply the exact lower name signature observed in Khalid's fight to
-- the first actor call. Restore the source, location and actor on return.
local file=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","redwood_caldawing.lua")
local handle=assert(io.open(file,"rb"))
local script=handle:read("*all")
handle:close()
local actor=os.getenv("RS_OUT"):find("/wrong/") and "0x15a6" or "0x1597"
local n
script,n=script:gsub("put%(0x9aa,0x1178%)[^\n]+","put(0x9aa,0x0b78) put(0x97a,0x1307) put(0x97c,0x0204) put(0x980,3) put(0x99e,"..actor..")")
assert(n==1)
assert(load(script))()
