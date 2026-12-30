# 2d new vfx — 2026-12-31 素材再取得・再合成台帳

保存/ダウンロード失敗分の再試行結果と、全749エフェクトシート再合成の記録。

## 取得結果
- PVFX Foundry 1.5.0（nerijs, itch.io, CC0）: 直接ダウンロードで取得成功（66MB zip、553点・26ファミリー）。https://nerijs.itch.io/pvfx-foundry
- jellyfish0「50 Assorted」（itch.io）: 直接ダウンロードで取得成功（451MB RAR、429ファイル）。加工可・クレジット不要・再配布/販売禁止。https://jellyfish0.itch.io/50-assorted
- Magnific（アカウント使用、Free plan、プレミアム購入なし）2点取得:
  - Tornado vortex by upklyak, ID 57171644, Free / Attribution Required
    https://www.magnific.com/free-vector/tornado-game-vortex-ui-vfx-storm-blast-trail-cartoon-vector-spell-effect-isolated-flash-wind-energy-mobile-interface-magician-vibrant-powerful-wizard-force-tunnel-asset-clipart-orange-green_57171644.htm
  - Set of sword attack slash and cut effect by upklyak, ID 35496115, Free / Attribution Required
    https://www.magnific.com/free-vector/set-sword-attack-slash-cut-effect_35496115.htm
  - ゲーム内クレジット（設定画面）に作者upklyakとMagnificを表記済み。生素材ZIPはコミットしない。

## 再合成
- 全749シート（スキル404/召喚mode24/ヒット24/システム10/敵266/ボス21）を、素材ベース＋スキル名モチーフ＋形状エンベロープで再生成。
- 素材ベース内訳: PVFX 579, pipoya 73, jellyfish 40, Magnific 32, ParticleFX 25
- 旋風系はMagnific竜巻またはPVFX whirlwind-cyclone-slash/tornado、斬撃系はMagnific剣撃またはPVFX melee系、音符はPVFX music-notes、触手はPVFX shadow-tendrils等、モチーフ対応表で割当。
- ParticleFX残りbuilds（7）は未使用（新素材で間に合ったため）。

## 保管先の原則
- CC0（PVFX）と台帳: 公開リポジトリ Game
- 再配布禁止由来（jellyfish0等）・クレジット必須（Magnific）由来の加工シートと生素材: 非公開リポジトリ Game-private
- 加工シート本体アーカイブは Game-private の asset/2d new vfx/processed-2026-12-31/ に分割保管（ブラウザアップロード）。
