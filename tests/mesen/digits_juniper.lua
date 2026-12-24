-- Same controller-only replay as Rowan with the MP masks and all labels.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local function dump(key,start,n)
    local data={}
    for i=0,n-1 do data[i+1]=string.char(emu.read(start+i,emu.memType.snesVideoRam)) end
    local f=assert(io.open(root..key..".bin","wb"))
    f:write(table.concat(data))
    f:close()
end
dofile(assert(os.getenv("RS_OPENING")):gsub("opening.lua","digits_rowan.lua"))
emu.addEventCallback(function()
    frame=frame+1
    local since=frame-13440
    if since>=0 and since<630 and (since%90<=16 or since%90==60) then
        dump(frame.."-mp",0x2480,192)
        dump(frame.."-tail",0x2240,64)
        dump(frame.."-stats",0x2540,1728)
    end
end,emu.eventType.endFrame)
