-- With a real Souffle save, use the journal and adjacent commands in both orders.
return function(root,hook,entry,read,word,fail,tick)
    local route=dofile(os.getenv('RS_BUSINESS'):gsub('basil_menu_join.lua','hemlock_aliases.lua'))
    local after=root:find('/after/',1,true)
    local keys
    if after then
        -- Equipment, Skills, Spells, Events twice and return to the field.
        keys={[330]='a',[780]='select',[990]='a',[1050]='down',[1110]='a',
            [1230]='b',[1320]='b',[1410]='down',[1500]='a',[1650]='a',
            [1770]='b',[1860]='b',[1950]='down',[2040]='a',[2190]='a',
            [2310]='b',[2400]='b',[2490]='down',[2580]='down',[2670]='a',
            [2820]='b',[2940]='a',[3060]='b',[3180]='b'}
    else
        -- Events, back to Equipment, Skills and Spells.
        keys={[330]='a',[780]='select',[930]='down',[990]='down',[1050]='down',[1110]='down',
            [1200]='a',[1380]='b',[1470]='up',[1530]='up',[1590]='up',[1650]='up',
            [1710]='a',[1770]='down',[1830]='a',[1950]='b',[2040]='b',
            [2100]='down',[2160]='a',[2280]='a',[2400]='b',[2460]='b',
            [2550]='down',[2610]='a',[2760]='a',[2880]='b',[2970]='b',[3060]='b'}
    end
    for _,pc in ipairs({0xc57ac5,0xc57b2b,0xc57c40,0xc5593c,0xc55c10,0xc5f4af})do
        hook(pc,function()
            if pc~=0xc5f4af or read(0x3728)~=255 then
                entry('use',string.format('%06X %04X %04X %04X',pc,word(0x3728),word(0x372a),word(0x60e)))
            end
        end)
    end
    route(root,hook,entry,read,word,fail,tick,keys)
end
