-- Display-only experiment, kept separate from the normal Willow replay.
return function(root,hook,read,word,frame,entry)
    local original=dofile(assert(os.getenv("RS_TEST")).."/willow-boss.lua")(root,hook,read,word,frame,entry)
    local widths={[0x3846]=6,[0x3828]=5,[0x3616]=4,[0x37a6]=6,[0x28b0]=5}
    local source,count,width
    local log=assert(io.open(root.."sizes.tsv","w"))
    local function write(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
    hook(0xC2CC7C,function()
        source=word(0x9aa)
        width=widths[source]
        count=read(0x980)
        if not width then return end
        local f=assert(io.open(root.."../"..source..".bin","rb"))
        local data=f:read("*a")
        f:close()
        for row=0,1 do
            for i=0,#data/2-1 do
                write(0x8440+512*row+i,data:byte(1+i+row*#data/2))
            end
        end
        -- Move the two right corners and repeat an existing edge tile.
        for _,base in ipairs({0x8240,0x8840}) do
            local old=base+32*count
            local new=base+#data/2-16
            for i=0,15 do
                write(new+i,read(old+i))
                for j=old,new-16,16 do write(j+i,read(old-16+i)) end
            end
        end
        if source==0x28b0 then write(0x980,width) end
    end)
    hook(0xC2CCA4,function()
        if width then
            log:write(string.format("%d %04X %d %d %04X\n",frame(),source,count,width,word(0x1920)))
            log:flush()
            write(0x980,count)
            width=nil
        end
    end)
    return original
end
