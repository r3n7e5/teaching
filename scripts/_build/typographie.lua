-- Typographie française : espaces insécables devant ; : ! ? », après «, guillemets « » pour les citations.
-- On écrit le Markdown « normalement » (espace ordinaire ou pas d'espace) : le filtre corrige au rendu.

local NBSP = '\u{00A0}'   -- espace insécable (devant « : »)
local NNBSP = '\u{202F}'  -- espace fine insécable (devant ; ! ? et à l'intérieur des guillemets)

local function espace_devant(ponct)
  if ponct == ':' then return NBSP end
  return NNBSP
end

-- « mot » / « mot ; » collés ou séparés par une espace ordinaire → espaces insécables.
local function corrige_str(s)
  -- Ponctuation haute collée au mot : « Bonjour! » → « Bonjour ! » (sauf URL, heures 20:30, smileys…).
  s = s:gsub('([%a\128-\255%)%]»])([;!?])', function(a, p) return a .. espace_devant(p) .. p end)
  s = s:gsub('«%s*', '«' .. NNBSP)
  s = s:gsub('%s*»', NNBSP .. '»')
  return s
end

function Inlines(inlines)
  local i = 1
  while i <= #inlines do
    local el = inlines[i]
    local nxt = inlines[i + 1]
    if el.t == 'Str' and not el.text:match('://') then
      el.text = corrige_str(el.text)
    end
    -- Espace ordinaire suivi d'une ponctuation haute ou d'un » : on la remplace par l'insécable adaptée.
    if el.t == 'Space' and nxt and nxt.t == 'Str' then
      local p = nxt.text:match('^([;:!?»])')
      if p then
        inlines[i] = pandoc.Str(p == '»' and NNBSP or espace_devant(p))
      end
    end
    -- « suivi d'une espace ordinaire.
    if el.t == 'Str' and el.text:match('«$') and nxt and nxt.t == 'Space' then
      inlines:remove(i + 1)
      el.text = el.text:gsub('«$', '«' .. NNBSP)
    end
    i = i + 1
  end
  return inlines
end

-- "citation" en Markdown → « citation » avec espaces fines.
function Quoted(el)
  if el.quotetype == 'DoubleQuote' then
    local out = pandoc.List({ pandoc.Str('«' .. NNBSP) })
    out:extend(el.content)
    out:insert(pandoc.Str(NNBSP .. '»'))
    return out
  end
end
