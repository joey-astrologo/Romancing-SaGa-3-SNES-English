-- Isolated display study. The ordinary assisted menu replay supplies the
-- commands and party data. Only the foreground plane of two help rows changes.
local root=assert(os.getenv("RS_OUT"))
local scenario=assert(root:match("/([^/]+)$"))
local scripts=assert(os.getenv("RS_OPENING")):match("^(.*/)")
local script=assert(({skills="tech_next.lua",spells="spell_list.lua"})[scenario])
local work=emu.memType.snesWorkRam
local function r(p) return emu.read(p,work) end
local function w(p) return r(p)+256*r(p+1) end
local function read(name)
    local f=assert(io.open(root.."/../"..scenario.."-"..name,"rb"))
    local bytes=f:read("*a")
    f:close()
    return bytes
end
local lines={}
for ptr,count,offset in read("rows.tsv"):gmatch("(%d+) (%d+) (%d+)") do
    lines[tonumber(ptr)]={count=tonumber(count),offset=tonumber(offset),
        before=read(ptr.."-old.bin"),after=read(ptr.."-new.bin")}
end
local active=nil
local log=assert(io.open(root.."/changes.tsv","w"))
emu.addMemoryCallback(function()
    if r(0x677)~=0xFD then return end
    local key=w(0x675)
    local row=lines[key]
    if row then
        assert(not active and w(0x60A)==row.offset and r(0x606)==row.count)
        active=key
    end
end,emu.callbackType.exec,0xC5DDA0,0xC5DDA0,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
    if not active then return end
    local row=lines[active]
    local start=0x2B28+row.offset
    assert(#row.before==#row.after and #row.after==row.count*32)
    for j=1,#row.before do assert(r(start+2*(j-1))==row.before:byte(j)) end
    for j=1,#row.after do emu.write(start+2*(j-1),row.after:byte(j),work) end
    log:write(active," ",row.count," ",row.offset,"\n")
    log:flush()
    active=nil
end,emu.callbackType.exec,0xC5DDA3,0xC5DDA3,emu.cpuType.snes,emu.memType.snesMemory)
dofile(scripts..script)
