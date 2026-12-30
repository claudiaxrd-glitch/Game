# VFX素材 staging

このフォルダは、GitHubの私的リポジトリ `claudiaxrd-glitch/Game` の `asset/VFX` へ移すために整理したアニメーション素材です。

**状態: stagingのみ。GitHubへのアップロードは未完了です。**

MuseのGitHubコネクタ `push-files` はUTF-8テキスト専用（最大16MiB）で、PNGを検証段階で `is not UTF-8` として拒否しました。そのため、バイナリ素材を壊さず全量送る公式経路はこの環境では確認できず、一部だけ送って完了扱いにはしていません。

## 内容

- 素材ファイル: 1238件
- 素材容量: 876698415 bytes（約836.1 MiB）
- ぴぽや倉庫 無料素材ZIP 53件の展開内容（Thumbs.db 1件のみ除外）
- ParticleFX Studio 直接ダウンロード12点
- 詳細は `manifest.csv` / `manifest.json` を参照

## 分類

- `slash/` 斬撃・爪・鎖
- `fire/` 炎
- `ice/` 氷・雪
- `lightning/` 雷・電気・天空レーザー
- `holy/` 聖・光・十字
- `dark/` 闇・ホラー・眼・魔結晶
- `magic-circle/` 魔法陣・ゲート・転移・大魔法
- `particle/` 粒子・煙・閃光・ヒット・弾幕・円盤・オーブ
- `barrier-aura/` 結界・オーラ・チャージ
- `nature/` 薔薇・月・星・水晶
- `summon-object/` 召喚・神秘オブジェクト
- `time-space/` 時間・ワープ・ブラックホール
- `basic/` 基本戦闘エフェクト
- `particlefx/` ParticleFX由来12点（内容別サブフォルダ付き）

ぴぽや素材は `ジャンル/元ZIP名/ZIP内パス` の形で配置し、ZIP内の日本語名はCP932から復元しています。素材そのものは改変していません。元ファイルも削除していません。

## ライセンス注意

- ぴぽや倉庫分は無料素材として取得したものです。素材データとしての販売・転売はせず、個別規約がある素材はそれを優先してください。
- ParticleFX Studio分は、私的プロジェクト内での保管・利用を前提としています。ライブラリやFXパックとしての再配布・再販はしないでください。
- リポジトリは私的（private）であることを確認済みです。公開リポジトリへ移さないでください。

## GitHubへpushする最小手順

認証済みの自分のGit環境またはGitHub Desktopで、私的リポジトリをcloneし、この `VFX` フォルダを `asset/VFX` としてコピーしてからコミット・pushしてください。

```bash
git clone https://github.com/claudiaxrd-glitch/Game.git
mkdir -p Game/asset
cp -a /path/to/vfx-github-staging/asset/VFX Game/asset/
cd Game
git add asset/VFX
git commit -m "Add VFX animation materials"
git push origin main
```

容量が約836MiBあるため、通常Gitでも最大ファイルは100MB未満ですが、リポジトリ肥大化を避けるならpush前にGit LFSの利用を検討してください。LFSを使う場合は、コピー前に `git lfs install` と対象拡張子の `git lfs track` を行い、`.gitattributes` も一緒にコミットしてください。

<!-- pipoya-effects-all-2026-12-30 -->
## 2026-12-30 ぴぽや倉庫エフェクト全件追加

- 無料エフェクト13カテゴリ全90 ZIP（既存53 + 新規37）の展開内容を収録。
- カテゴリ: 戦闘(基本/物理/物理2/汎用/汎用2/特殊/属性/モンスター/大技)、イベント1/2、全画面、パーツ。
- 有料素材集の無料版・お試し版、アニメーション素材1は含まない。
- 素材ファイル総数: 1820件 / 1400925732 bytes（manifest.csv/json参照）。
- ぴぽや無料素材規約: 商用・加工可、素材データの販売(転売)禁止、無償再配布は規約付き。https://pipoya.net/sozai/terms-of-use/
- 本リポジトリはprivate。公開リポジトリへ移さないこと。
