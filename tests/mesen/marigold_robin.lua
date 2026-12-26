-- Extra fallback checks at the native speech call. Use the same saved
-- battle and Mesen trace format as the original Verbena trial.
local path=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","orchid.lua")
local f=assert(io.open(path,"rb"))
local text=f:read("*all")
f:close()
local added=[[local rows={
    cross={0x287e,0x153d,0x0d0e,11},crosser={0x287e,0x154c,0x0712,7},
    palace={0x2b62,0x154c,0x0712,7},other={0x29c8,0x155b,0x130f,10},
    split={0x29fa,0x155b,0x130f,10},tomahawk={0x29f0,0x155b,0x1310,9},
    blunt={0x2950,0x153d,0x0d0e,11},brusque={0x2874,0x153d,0x0d0e,11},
    old={0x2b94,0x155b,0x130e,11},
]]
text=text:gsub('local rows={',added)
text=text:gsub('word%(0x9aa,row%[1%]%)',[[word(0x9aa,row[1])
            word(0xd51b,0x0b4a)]])
text=text:gsub('0x5edea0,','0x5edea0,0x5ede7b,0xd9e57a,0x6db210,0x6db290,')
assert(load(text))()
