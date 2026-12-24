-- Use only controller input. Sarah speaks her own name in the opening.
return function(root,hook,entry,read,word,fail,tick)
    local keys,shots={},{}
    local julian=os.getenv("RS_HERO")=="Julian"
    local frame,hold=0,0
    if not julian then keys[300]="down" end
    keys[330]="a"
    keys[540]="a"
    shots[560]="initial"
    local at=570
    for key in os.getenv("RS_BUTTONS"):gmatch("%a+") do
        keys[at]=key
        at=at+30
    end
    shots[at-10]="typed"
    if os.getenv("RS_PREVIEW")=="1" then shots[at-40]="preview" end
    keys[at]="start"
    keys[at+30]="start"
    shots[at+20]="stars"
    shots[at+80]="weapons"
    shots[at+110]="profile"
    local function bytes()
        local name=""
        for i=0,7 do name=name..string.format("%02X",read(0xf300+i)) end
        return name
    end
    hook(0xC01B4C,function() entry("scene",string.format("%03X",word(0x8D))) end)
    hook(0xC6A200,function()
        if read(0x7a)==0x7e and hold==0 then
            hold=frame-frame%30+30
            shots[hold+20]="dialogue"
            entry("lookup",bytes())
        end
    end)
    emu.addEventCallback(function()
        local key=keys[frame-frame%30]
        if frame>=120 and frame<300 then key="start"
        elseif frame>=at+60 then key="a" end
        if key and frame-frame%30~=hold and frame%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame>=560 and frame<=at and frame%30==20 then
            entry("cursor",string.format("%d %d %d %d %s",read(0x3d85),read(0x3d87),read(0x3d88),read(0x3d89),bytes()))
        end
        if shots[frame] then
            entry(shots[frame],bytes())
            local f=assert(io.open(root..shots[frame]..".png","wb"))
            f:write(emu.takeScreenshot())
            f:close()
        end
        if frame==at+(julian and 200 or 1400) then entry("done",bytes()) emu.stop(0) end
    end,emu.eventType.endFrame)
end
