-- Filtre appliqué par build.py pour la sortie Word (--docx) : traduit les blocs de la charte en styles du
-- modèle reference.docx (généré par reference-docx.py). Sans effet sur les autres formats.

if FORMAT ~= 'docx' then return {} end

local TITRES = {
  objectifs = 'Objectifs', prerequis = 'Prérequis', info = 'À savoir', astuce = 'Astuce',
  attention = 'Attention', solution = 'Corrigé', ['a-completer'] = 'À compléter',
}
local STYLES = {
  objectifs = 'Encadre Objectifs', prerequis = 'Encadre Prerequis', info = 'Encadre Info',
  astuce = 'Encadre Astuce', attention = 'Encadre Attention', solution = 'Encadre Corrige',
  encadre = 'Encadre Info', ['a-completer'] = 'Encadre Attention',
}

local function xml(s) return pandoc.RawBlock('openxml', s) end

-- Zone de réponse : n paragraphes vides au style « Reponse », qui forment un seul cadre où taper.
local function zone(n)
  local function ligne(espace)
    return '<w:p><w:pPr><w:pStyle w:val="Reponse"/>' .. espace .. '</w:pPr></w:p>'
  end
  if n == 1 then return xml(ligne('<w:spacing w:before="80" w:after="140"/>')) end
  return xml(ligne('<w:spacing w:before="80"/>') .. string.rep(ligne(''), n - 2) .. ligne('<w:spacing w:after="140"/>'))
end

-- Dans un encadré, une liste à puces devient des paragraphes « • … » : ils prennent le fond de l'encadré.
local function sans_puces(blocs)
  local res = pandoc.List()
  for _, b in ipairs(blocs) do
    if b.t == 'BulletList' then
      for _, item in ipairs(b.content) do
        local premier = item[1]
        if #item == 1 and (premier.t == 'Plain' or premier.t == 'Para') then
          local contenu = pandoc.List { pandoc.Str('•\u{00A0}') }
          contenu:extend(premier.content)
          res:insert(pandoc.Para(contenu))
        else
          res:extend(item)
        end
      end
    else
      res:insert(b)
    end
  end
  return res
end

local function est_zone(b)
  return b.t == 'RawBlock' and b.text:find('w:val="Reponse"', 1, true)
end

function Div(el)
  if el.classes:includes('reponse') then
    return zone(tonumber(el.attributes['lignes']) or 3)
  end
  for _, classe in ipairs(el.classes) do
    if STYLES[classe] then
      local blocs = pandoc.List()
      if TITRES[classe] then
        local titre = pandoc.text.upper(TITRES[classe])
        blocs:insert(pandoc.Para { pandoc.Span({ pandoc.Str(titre) }, { ['custom-style'] = 'Encadre Titre' }) })
      end
      blocs:extend(sans_puces(el.content))
      return pandoc.Div(blocs, { ['custom-style'] = STYLES[classe] })
    end
  end
end

-- Pastille de barème ou de durée.
function Span(el)
  if el.classes:includes('points') then
    return pandoc.Span(el.content, { ['custom-style'] = 'Points' })
  end
end

-- # Titre {.saut-page} : saut de page avant le titre.
function Header(el)
  if el.classes:includes('saut-page') then
    return { xml('<w:p><w:r><w:br w:type="page"/></w:r></w:p>'), el }
  end
end

-- La question placée juste avant une zone de réponse ou un tableau à remplir passe en gras.
function Blocks(blocs)
  for i = 1, #blocs - 1 do
    local b, suivant = blocs[i], blocs[i + 1]
    local a_remplir = est_zone(suivant) or (suivant.t == 'Div' and suivant.classes:includes('grille'))
    if b.t == 'Para' and a_remplir then
      blocs[i] = pandoc.Para { pandoc.Strong(b.content) }
    end
  end
  return blocs
end

-- Sous-titre (type de document · module · client · année · version), mention de droits, ligne « Nom ».
function Pandoc(doc)
  local m = doc.meta
  local function texte(cle)
    local v = m[cle]
    if v == nil then return nil end
    v = pandoc.utils.stringify(v)
    if v == '' then return nil end
    return v
  end

  local morceaux = {}
  for _, cle in ipairs { 'sous-titre', 'module', 'client', 'annee' } do
    if texte(cle) then morceaux[#morceaux + 1] = texte(cle) end
  end
  if texte('version') then morceaux[#morceaux + 1] = 'version ' .. texte('version') end
  if #morceaux > 0 then
    m.subtitle = pandoc.MetaInlines { pandoc.Str(table.concat(morceaux, ' · ')) }
  end

  local debut = pandoc.List()
  if texte('droits-titulaire') then   -- même texte que sous le bandeau du PDF (template.html)
    local mention = '© ' .. (texte('annee') and texte('annee') .. ' ' or '') .. texte('droits-titulaire')
      .. '. Tous droits réservés, sauf mentions contraires. ' .. (texte('droits-mention') or '')
    debut:insert(pandoc.Div({ pandoc.Para { pandoc.Str(mention) } }, { ['custom-style'] = 'Mention' }))
  end
  -- Documents à rendre (TP, TD, évaluations) : l'étudiant s'identifie en tête. « docx-nom: false » pour l'éviter.
  local genre = texte('sous-titre') or ''
  local a_rendre = genre:find('Travaux') or genre:find('valuation')
  if a_rendre and texte('docx-nom') ~= 'false' then
    debut:insert(pandoc.Para { pandoc.Strong { pandoc.Str('Nom et prénom :') } })
    debut:insert(zone(1))
  end
  debut:extend(doc.blocks)
  doc.blocks = debut
  doc.meta = m
  return doc
end
