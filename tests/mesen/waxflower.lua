-- Isolate the live speech caller with the prior Haworthia and Robin controls.
local path=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","haworthia.lua")
local f=assert(io.open(path,"rb"))
local text=f:read("*all")
f:close()
text=text:gsub("piercemap={","eye={0x2da6,0x153d,0x0d13,6},eyemap={0x2da6,0x153d,0x0d13,6},piercemap={")
text=text:gsub("word%(0xd51b,ev%)","if tag:match('^eye') then ev=tag=='eyemap' and 0xb44 or 0x4a1 end word(0xd51b,ev)")
assert(load(text))()
