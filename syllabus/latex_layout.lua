-- Presentation only: all syllabus facts come from Markdown.
local function latex(blocks)
  return pandoc.write(pandoc.Pandoc(blocks), 'latex', {wrap_text='none'})
end
local function inline_tex(inlines)
  return latex({pandoc.Plain(inlines)}):gsub('%s+$', '')
end
local function plain(inlines) return pandoc.utils.stringify(inlines) end
local function clean_inline(el)
  if el.format == 'html' and el.text:lower():match('^<br%s*/?>$') then return pandoc.LineBreak() end
  error('Unsupported raw inline in syllabus: ' .. el.text)
end
local function clean_block(el)
  if el.format == 'html' then
    local marker = el.text:match('^<!%-%- syllabus:block (b%d%d%d) %-%->$')
    if marker then return pandoc.RawBlock('latex', '% syllabus:block ' .. marker) end
    if el.text:match('^<!%-%-') then return {} end
  end
  error('Unsupported raw block in syllabus: ' .. el.text)
end
local function cell_tex(cell, header, align)
  local alignment = align == 'AlignRight' and '\\raggedleft' or (align == 'AlignCenter' and '\\centering' or '\\raggedright')
  return '\\begin{minipage}[t]{\\linewidth}\\setlength{\\parskip}{0pt}\\vspace{1.5pt}' .. alignment .. ' ' .. (header and '\\color{white}\\bfseries ' or '') .. latex(cell.contents) .. '\\par\\vspace{1.5pt}\\end{minipage}'
end
local function table_tex(t)
  local rows = {}
  for _, r in ipairs(t.head.rows) do rows[#rows+1] = r end
  local header_count = #rows
  for _, body in ipairs(t.bodies) do
    for _, r in ipairs(body.head) do rows[#rows+1] = r end
    for _, r in ipairs(body.body) do rows[#rows+1] = r end
  end
  for _, r in ipairs(t.foot.rows) do rows[#rows+1] = r end
  if #rows < 2 then error('Syllabus tables require a header and body') end
  local label = pandoc.utils.stringify(rows[1].cells[1].contents)
  local key_value = label == 'Calendar entry' or label == 'Prerequisites' or label == 'Course contact' or label == 'Late submissions'
  local n = #t.colspecs
  local weights = ({[2]={0.17,0.83},[3]={0.38,0.19,0.43},[4]={0.35,0.09,0.24,0.32},[5]={0.22,0.09,0.22,0.12,0.35}})[n]
  local compact_ga = label == 'KBE' and n == 12
  local compact_au = label == 'Measure' and n == 7
  if compact_ga then
    weights={}; for i=1,12 do weights[i]=1/12 end
  elseif compact_au then weights={0.15,0.1416667,0.1416667,0.1416667,0.1416667,0.1416667,0.1416665}
  elseif label == 'Assessment' and pandoc.utils.stringify(rows[1].cells[4].contents) == 'Outcomes / GAs' then
    weights = n == 4 and {0.205,0.10,0.165,0.53} or {0.205,0.10,0.165,0.215,0.315}
  elseif label == 'GA' then weights={0.10,0.42,0.48}
  elseif label == 'Week' then weights={0.14,0.86}
  elseif label == 'Category' then weights={0.54,0.27,0.19}
  elseif label == 'Activity' then weights={0.20,0.61,0.19}
  elseif label == 'Assessment or stage' then weights={0.20,0.52,0.28}
  elseif key_value then weights={0.32,0.68}
  end
  if not weights then error('Unsupported syllabus table width') end
  local spec = '|'
  for i=1,n do spec=spec .. 'p{\\dimexpr ' .. weights[i] .. '\\linewidth-2\\tabcolsep-1.6\\arrayrulewidth\\relax}|' end
  local function row_tex(row, header)
    local cells={}
    for i,c in ipairs(row.cells) do
      if c.row_span ~= 1 or c.col_span ~= 1 then error('Merged syllabus cells are unsupported') end
      local align='AlignLeft'
      if compact_ga or compact_au then align='AlignCenter' end
      if label=='Week' and i==1 then align='AlignCenter' end
      if label=='Category' and i>1 then align='AlignRight' end
      if label=='Engineering graduate attribute' and i==2 then align='AlignCenter' end
      cells[#cells+1]=cell_tex(c,header,align)
    end
    return (header and '\\rowcolor{SyllabusNavy}\n' or '') .. table.concat(cells,' & ') .. ' \\\\\\hline\n'
  end
  local padding = compact_ga and '\\setlength{\\tabcolsep}{2pt}' or ''
  local out={'{\\small' .. padding .. '\n\\begin{longtable}{' .. spec .. '}\n\\hline\n'}
  local start=1
  if not key_value then
    local head=row_tex(rows[1],true)
    out[#out+1]=head .. '\\endfirsthead\n\\hline\n' .. head .. '\\endhead\n'
    start=2
  end
  out[#out+1]='\\endfoot\n\\endlastfoot\n'
  for i=start,#rows do
    out[#out+1]=((i-start)%2==0 and '\\rowcolor{SyllabusPale}\n' or '') .. row_tex(rows[i],false)
  end
  out[#out+1]='\\end{longtable}\n}'
  return pandoc.RawBlock('latex',table.concat(out))
end
function Pandoc(doc)
  doc=doc:walk({RawInline=clean_inline,RawBlock=clean_block,Str=function(el)
    if el.text:find('ʷ',1,true) or el.text:find('̓',1,true) then
      return pandoc.RawInline('latex','{\\syllabusphoneticfont ' .. inline_tex({el}) .. '}')
    end
  end})
  local blocks={}
  for _, b in ipairs(doc.blocks) do
    if b.t=='Para' then
      local num,label=plain(b.content):match('^(%d%d)%s+/%s+(.+)$')
      if num then b=pandoc.RawBlock('latex','\\syllabuslabel{'..num..'}{'..inline_tex({pandoc.Str(label)})..'}') end
    elseif b.t=='Header' then
      if b.level==3 and plain(b.content)=='Meetings and contact hours' then
        blocks[#blocks+1]=pandoc.RawBlock('latex','\\Needspace{225pt}')
      elseif b.level==3 and plain(b.content)=='Teaching term 2' then
        blocks[#blocks+1]=pandoc.RawBlock('latex','\\clearpage')
      end
      if b.level==1 then
        local title = inline_tex(b.content)
        title = title:gsub(' (%([^()]+credits?%))$', ' \\syllabuscredits{%1}')
        b=pandoc.RawBlock('latex','\\syllabustitle{'..title..'}')
      elseif b.level==2 then b=pandoc.RawBlock('latex','\\syllabusheading{'..inline_tex(b.content)..'}')
      elseif b.level==3 then b.level=2
      elseif b.level==4 then b.level=3 end
    elseif b.t=='Table' then b=table_tex(b) end
    blocks[#blocks+1]=b
  end
  doc.blocks=blocks
  return doc
end
