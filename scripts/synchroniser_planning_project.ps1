param([switch]$Apply)
$ErrorActionPreference = 'Stop'
# Authentification préalable : gh auth login ; gh auth refresh -s project
function GhJson {
  param([string[]]$Arguments)
  $raw = & gh @Arguments
  if ($LASTEXITCODE -ne 0) { throw "Échec gh : $($Arguments -join ' ')" }
  return ($raw -join "`n" | ConvertFrom-Json)
}
$owner = 'GemimaOndele'
$number = '8'
$repo = 'GemimaOndele/Causal-AI-and-Causal-Machine-Learning-Project'
$project = GhJson @('project','view',$number,'--owner',$owner,'--format','json')
if ($project.id -ne 'PVT_kwHOB6osr84BumcC') { throw 'Identifiant du tableau inattendu.' }
$fields = GhJson @('project','field-list',$number,'--owner',$owner,'--limit','100','--format','json')
$due = @($fields.fields | Where-Object { $_.name -in @('Date cible','Date de fin','Date d’échéance','Due date','Target date','Échéance','Date limite','Date de remise','Date de livraison','End date') -and $_.dataType -eq 'DATE' })
if ($due.Count -gt 1) { throw 'Plusieurs champs Date possibles : choisir un nom unique avant de lancer.' }
if ($due.Count -eq 0) {
  $fields.fields | Select-Object name,dataType,id | Format-Table
  if (-not $Apply) { Write-Host "Aperçu : créer le champ Date cible avec -Apply si aucun champ de fin n'existe."; return }
  $due = @(GhJson @('project','field-create',$number,'--owner',$owner,'--name','Date cible','--data-type','DATE','--format','json'))
}
$fieldId = $due[0].id
if (-not $fieldId) { throw 'Champ date non trouvé.' }
$days = @(5,6,6,7,7,7,8,9,10,11,11,7,8,10,10,11,12,12,13,14,15,16)
$items = GhJson @('project','item-list',$number,'--owner',$owner,'--limit','100','--format','json')
$plan = @()
for ($i=1; $i -le 22; $i++) {
  $url = "https://github.com/$repo/issues/$i"
  $matched = @($items.items | Where-Object { $_.content.url -eq $url })
  if ($matched.Count -ne 1) { throw "Ticket $i introuvable ou dupliqué dans le tableau." }
  $plan += [pscustomobject]@{ Number=$i; Id=$matched[0].id; Date=('2026-12-{0:00}' -f $days[$i-1]) }
}
$plan | Format-Table
if (-not $Apply) { Write-Host 'Aperçu uniquement. Relancer avec -Apply pour modifier les dates.'; return }
foreach ($p in $plan) {
  & gh project item-edit --id $p.Id --project-id $project.id --field-id $fieldId --date $p.Date
  if ($LASTEXITCODE -ne 0) { throw "Mise à jour échouée au ticket $($p.Number) ; relancer après correction." }
}
Write-Host '22 dates écrites ; vérifier la vue Feuille de route.'
