# processed-2026-12-30-fx4 — エフェクト全面作り直し（第2次）

2Dハクスラゲーム v1 の全エフェクトシートを、スキル名の名詞要素
（旋風・十字・薔薇・触手・音符・魔眼など）が目に見える形で作り直した加工素材。

## 構成（1シート＝3層合成）
1. 素材ベース層: 本リポジトリ `asset/VFX` のぴぽや倉庫素材、または
   `asset/VFX/particlefx` の ParticleFX Studio 素材（既存12件）を、
   マスタリー／属性色へ色相シフトして低アルファで敷く。
2. モチーフ層: スキル名の名詞要素を手続き描画したグリフ（旋風の螺旋円錐、
   十字、薔薇と花弁、触手、魔眼、音符、鐘、月、彗星、霊符、魔法陣など）。
3. 形状エンベロープ層: 斬撃弧・扇・放射リング・設置円・落下・ビーム等の形状。

## 出所・ライセンス
- ぴぽや倉庫（https://pipoya.net/sozai/）: 無料素材。商用・改変可、素材自体の販売不可。
- ParticleFX Studio（https://particlefx.studio/）: 無料プランで取得済みの12件
  （blood-moon-aura / hypno-gaze / soul-fire / aegis-shield / angelic-wings /
  holy-pillar / ice-crystal-growth / thunder-god-strike / rose-petal-burst /
  sword-slash-arc / black-hole-vortex / time-stop）をフレーム抽出して使用。
  2026年12月のライブラリダウンロード枠（月15件）は使い切りのため、
  今回の新規ダウンロードは0件。不足モチーフは2027年1月1日の枠回復後に取得予定。
- 元の素材は上書き・削除していない。本フォルダは加工版のみ。

## 台帳
`manifest.csv` に全シートのキー・ファイル名・フレーム数・モチーフ・形状・
素材ベース・加工内容を記録。カテゴリ別サブフォルダ:
player-skills / player-transmuter / player-toggle / player-summon-mode /
hit / system / enemy / boss。
