local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local function dump(key,start,n)
    local bytes={}
    for i=0,n-1 do bytes[#bytes+1]=string.char(emu.read(start+i,emu.memType.snesVideoRam)) end
    local f=assert(io.open(root..key..".bin","wb"))
    f:write(table.concat(bytes))
    f:close()
end
dofile(assert(os.getenv("RS_OPENING")):gsub("opening.lua","digits_alder.lua"))
emu.addEventCallback(function()
    frame=frame+1
    local since=frame-13440
    if since>=0 and since<630 and (since%90<=16 or since%90==60) then
        dump(frame.."-lp",0x2280,256)
    end
end,emu.eventType.endFrame)
