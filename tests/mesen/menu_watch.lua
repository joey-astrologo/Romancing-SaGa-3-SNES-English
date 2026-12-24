-- Observe only mapped ROM. The 7E and 7F banks are work RAM, not mirrors.
return function(root,hook,read,word,frame,standalone)
    if not standalone then dofile(assert(os.getenv("RS_WATCH_WINDOWS")))(root,hook,read,word,frame) end
    local out=assert(io.open(root.."access.tsv","w"))
    local function record(addr)
        out:write(string.format("%d %06X\n",frame(),addr))
        out:flush()
    end
    local function watch(first,limit)
        for _,kind in ipairs({emu.callbackType.read,emu.callbackType.exec}) do
            emu.addMemoryCallback(record,kind,first,limit-1,emu.cpuType.snes,emu.memType.snesMemory)
        end
    end
    for line in io.lines(root.."ranges.tsv") do
        local a,b=line:match("^(%x+) (%x+)$")
        a,b=tonumber(a,16),tonumber(b,16)
        assert(a<b and b<=0x400000 and a>>16==(b-1)>>16)
        -- Dedicated one-byte probes for the high halves of the final
        -- 16-bit reads in Grove's star and weapon loops.
        if a==0x26ed08 and b==a+1 then
            local edges=assert(io.open(root.."edges.tsv","w"))
            for _,pc in ipairs({0xe6e2f0,0xe6e2f3,0xe6e333,0xe6e336}) do
                hook(pc,function()
                    local s=emu.getState()
                    local x=s["cpu.x"]
                    if x==(pc<0xe6e300 and 1119 or 1151) then
                        edges:write(string.format("%d %06X %04X %04X %04X %02X\n",
                            frame(),pc,x,s["cpu.y"],s["cpu.a"],s["cpu.ps"]&0x30))
                        edges:flush()
                    end
                end)
            end
        end
        watch(0xc00000+a,0xc00000+b)
        if a<0x3e0000 then watch(0x400000+a,0x400000+b) end
        local upper=math.max(a,(a&0xff0000)+0x8000)
        if upper<b then
            watch(upper,b)
            watch(0x800000+upper,0x800000+b)
        end
    end
end
