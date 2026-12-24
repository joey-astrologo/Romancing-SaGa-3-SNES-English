-- Pin the exact transfer frame when the original Punch command returns.
return function(root,hook,entry,read,word,fail,tick)
    local path=os.getenv("RS_BUSINESS"):gsub("item_attack_punch.lua$","item_help_use.lua")
    local supreme=root:find("/supreme/",1,true)~=nil
    local first=supreme and 10009 or 9919
    local function record(key,value)
        if key=="battle" and supreme then
            for _,addr in ipairs({0xf047,0xf048}) do
                emu.write(addr,2,emu.memType.snesWorkRam)
                entry("extra",string.format("%04X %02X",addr,read(addr)))
            end
        end
        entry(key,value)
    end
    dofile(path)(root,hook,record,read,word,fail,function()
        local frame=tick()
        if frame>=first and frame<first+18 then
            local out=assert(io.open(root..frame..".vram","wb"))
            local block={}
            for i=0,65535 do block[i+1]=string.char(emu.read(i,emu.memType.snesVideoRam)) end
            out:write(table.concat(block)) out:close()
        end
        return frame
    end)
end
