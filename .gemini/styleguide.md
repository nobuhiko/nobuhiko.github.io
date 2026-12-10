# Gemini Code Review スタイルガイド (nobuhiko.github.io / umiushi-lab.com)

## 基本方針
- レビューコメントと PR サマリーはすべて**日本語**で簡潔に記述する。
- `main` マージで Cloudflare Workers 本番へ自動デプロイされるため、公開サイトを壊す変更を優先的にチェックする。

## このリポジトリ固有の観点
- 既存 URL（プライバシーポリシー・特商法 `/tokushoho`・`/shisa/` 等）や `worker/index.js` のリダイレクト挙動を壊していないか。
- `CNAME` を削除していないか、公開不要な内部ツール・設定ファイルが `.assetsignore` から漏れていないか。
- `worker/index.js` のアクセス計測ロジックで IP や端末情報など不要な個人情報を保存していないか、計測用画像パスの重複がないか。
- `/ec-cube/plugin-links.json` や `sitemap.xml` などの構文・リンク切れがないか。
