-- Exercise one source and lower panel per deterministic forest Defend.
local d=assert(os.getenv("RS_OUT")).."/"
local tests=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","")
local function loadfiletext(path)
 local handle=assert(io.open(path,"rb"))
 local s=handle:read("*all")
 handle:close()
 return s
end
local card=loadfiletext(d.."../arguments.txt")
local name,origin,shape,cells,actor=card:match("^(%d+) (%d+) (%d+) (%d+) (%d+)")
assert(actor)
local actorScript=loadfiletext(tests.."redwood_caldawing.lua")
local n
actorScript,n=actorScript:gsub("put%(0x9aa,0x1178%)[^\n]+",string.format(
  "put(0x9aa,%s) put(0x97a,%s) put(0x97c,%s) put(0x980,%s) put(0x99e,%s)",name,origin,shape,cells,actor))
assert(n==1)
actorScript,n=actorScript:gsub("\ndofile%([^\n]+","")
assert(n==1)
assert(load(actorScript))()
local fight=loadfiletext(tests.."battle_shortcuts.lua")
fight,n=fight:gsub("defend=13200","defend=10735")
assert(n==1)
assert(load(fight))()
