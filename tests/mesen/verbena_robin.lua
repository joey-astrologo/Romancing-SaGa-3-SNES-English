-- Reuse Orchid's live speech caller. The owner, event and text arguments
-- are deliberately supplied only for these clock and identity experiments.
local path=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","orchid.lua")
local f=assert(io.open(path,"rb"))
local text=f:read("*all")
f:close()
local added=[[local rows={
    feint={0x2b62,0x155b,0x1312,7},pierce={0x2b94,0x155b,0x130e,11},screw={0x2ba8,0x155b,0x130d,12},
    feintmap={0x2b62,0x155b,0x1312,7},piercemap={0x2b94,0x155b,0x130e,11},screwmap={0x2ba8,0x155b,0x130d,12},
    missed={0x2b94,0x154c,0x130e,11},earlier={0x28ec,0x153d,0x0912,7},
]]
text=text:gsub('local rows={',added)
text=text:gsub('word%(0x9aa,row%[1%]%)',[[word(0x9aa,row[1])
            word(0xd51b,tag:match("map$")and 0x1b3c or 0x0b3c)]])
text=text:gsub('0x5edea0,','0x5edea0,0x6db210,0x6db290,0x6db300,0x6db340,0x6db380,')
assert(load(text))()
