return function(root,hook,entry,read,word,fail,tick)
    local frame,hold=0,0
    local function bytes(start)
        local out=""
        for i=start,start+7 do out=out..string.format("%02X",read(i)) end
        return out
    end
    hook(0xC01B4C,function() entry("scene",string.format("%03X",word(0x8D))) end)
    local function glyph()
        if read(0x7a)==0x7e then
            if hold==0 then hold=frame-frame%30+30 end
            entry("glyph",string.format("%04X %04X %s",word(0x78),word(0x8D),bytes(0xD56D))) end
    end
    hook(0xFF2001,glyph)
    hook(0xC6A200,function()
        if os.getenv("RS_NAME_DISPATCH")=="early" then glyph() end
    end)
    hook(0xFF2066,function()
        if read(0x7A)~=0x7E then return end
        local block=""
        for pos=0xD33F,0xD37E do block=block..string.format("%02X",read(pos)) end
        entry("block",string.format("%04X %04X %s",word(0x78),word(0x7B),block))
    end)
    hook(0xC01BC6,function()
        local pc=word(0x78)
        if read(0x7A)==0xFC and (pc==0xE336 or pc==0xE59C or pc==0xE59E) then
            entry("resume",string.format("%04X",pc))
        end
    end)
    local keys = {[540]="a",[570]="down",[600]="b",[630]="b",[660]="a",
                  [690]="up",[720]="right",[750]="down",[780]="right",[810]="a",
                  [840]="right",[870]="a",[900]="right",[930]="a",[960]="right",[990]="a",
                  [1020]="down",[1050]="right",[1080]="a",[1110]="right",[1140]="a",
                  [1170]="right",[1200]="a",[1230]="a",[1260]="start",[1290]="start"}
    local mode=os.getenv("RS_NAME_CASE")
    local last=mode=="full" and 6500 or 2640
    local resume=1320
    if mode=="default" then
        keys={[540]="a",[600]="start",[630]="start",[660]="start"}
        resume=690
    elseif mode=="edge" then
        keys={[540]="a",[570]="down",[600]="b",[630]="b",[660]="up",[690]="right",
              [720]="down",[750]="right",[780]="right",[810]="down",[840]="down",
              [870]="down",[900]="down",[930]="down",[960]="a",[990]="a",
              [1020]="start",[1050]="start"}
        resume=1080
    elseif mode=="narrow" or mode=="wide" or mode=="seam" or mode=="caps" then
        keys={[540]="a",[570]="down",[600]="b",[630]="b",[1260]="start",[1290]="start"}
        local seq = {}
        if mode=="narrow" then
            seq={"right","right","right","down","a","up","up","right","down","down"}
        elseif mode=="wide" then
            seq={"right","right","down","down","down","down"}
        elseif mode=="caps" then
            seq={"right","right","right","down"}
        end
        for i,key in ipairs(seq) do keys[630+30*i]=key end
        for i=1,(mode=="narrow" and 8 or 9) do keys[630+30*(#seq+i)]="a" end
    end
    emu.addEventCallback(function()
        local key = keys[frame-frame%30]
        if frame>=120 and frame<300 then key="start"
        elseif frame>=300 and frame<304 then key="down"
        elseif frame>=330 and frame<334 then key="a"
        elseif frame>=resume then key="a" end
        if key and frame-frame%30~=hold and frame%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame>=540 and frame<=1460 and frame%30==20 or frame>=1500 and frame<=2640 and frame%30==0
            or hold>0 and frame==hold+20 or frame>=5700 and frame%10==0 then
            entry("state",string.format("%02X %02X %02X %02X %s",read(0x3D85),read(0x3D87),read(0x3D88),read(0x3D89),bytes(0xF300)))
            local out=assert(io.open(root..frame..".png","wb"))
            out:write(emu.takeScreenshot())
            out:close()
        end
        if frame==last then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
