-- Observe the unmodified final lighting cycle for a given action sequence.
local path=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","redwood_light.lua")
local f=assert(io.open(path,"rb"))
local script=f:read("*all")
f:close()
local text,n=script:gsub("local script=root:find.*","local script='basil_actions.lua'\ndofile(assert(os.getenv('RS_OPENING')):gsub('opening%%.lua$',script))")
assert(n==1)
assert(load(text))()
