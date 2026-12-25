# MCP Client Setup

日本語タイトル: MCPクライアント接続例

classification: SAFE_CANDIDATE
audience: public-alpha-user

## 目的

このページは、Agent Personal Vault のraw-free MCP stdio serverを、Codex、Claude Desktop、Claude Code、その他のMCPクライアントから試すための最小設定例です。

ここではdummy dataか、ローカルで扱ってよい値だけを使ってください。MCP serverはraw値を返すtoolを公開しません。raw値が必要な場合は、MCPでconsent requestを作り、人間がGUIまたはCLIで承認したあと、CLI `get` で1 keyだけ取得します。

## 前提

ローカルでCLIを使える状態にします。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -e .
export APV_STORE="$(mktemp -d)/vault.json"

agent-personal-vault --store "${APV_STORE:?}" init
printf 'Example\n' | agent-personal-vault --store "${APV_STORE:?}" set FAMILY_NAME --stdin --purpose "dummy local mcp setup"
printf 'Taro\n' | agent-personal-vault --store "${APV_STORE:?}" set GIVEN_NAME --stdin --purpose "dummy local mcp setup"
printf 'taro@example.test\n' | agent-personal-vault --store "${APV_STORE:?}" set EMAIL --stdin --purpose "dummy local mcp setup"
agent-personal-vault --store "${APV_STORE:?}" context --task "応募フォームの氏名とメール連絡先を下書きする"
```

MCPクライアント設定では、`$APV_STORE` ではなく実際の絶対パスを使うのが確実です。editable installのconsole scriptが見つからない場合や、MCPクライアントがshellの仮想環境を引き継がない場合は、`apv-mcp` ではなく `/absolute/path/to/venv/bin/apv-mcp` のように絶対パスを指定してください。

## Codex

CodexはMCP設定を `~/.codex/config.toml` または信頼済みprojectの `.codex/config.toml` に置けます。CLIで追加する場合:

```sh
codex mcp add agent-personal-vault -- apv-mcp --store /absolute/path/to/vault.json
```

TOMLで書く場合:

```toml
[mcp_servers.agent-personal-vault]
command = "apv-mcp"
args = ["--store", "/absolute/path/to/vault.json"]
```

Codex内では `/mcp` で接続状態を確認します。

## Claude Desktop

Claude Desktopの設定ファイルに `mcpServers` を追加します。macOSでは通常 `~/Library/Application Support/Claude/claude_desktop_config.json`、Windowsでは通常 `%APPDATA%\Claude\claude_desktop_config.json` です。

この設定はユーザーlevelのClaude Desktop設定を変更し、アプリ再起動が必要です。共有中のDesktop作業を妨げる可能性があるため、検証や自動化でClaude Desktop本体UIを操作する場合は、事前に明示承認を取り、別モニター、テスト用プロファイル、専用時間帯など人間作業を邪魔しない条件で行ってください。通常の接続確認は、まずterminal上の `apv-mcp` stdio JSON-RPCとCLI/GUI/APIで行うのが安全です。

```json
{
  "mcpServers": {
    "agent-personal-vault": {
      "command": "apv-mcp",
      "args": ["--store", "/absolute/path/to/vault.json"]
    }
  }
}
```

保存後、Claude Desktopを完全に終了して再起動します。表示されない場合は、設定JSONの構文、`apv-mcp` のパス、storeの絶対パス、Claude DesktopのMCPログを確認してください。

## Claude Code Project Config

Claude Codeでproject-localに置く場合は、project rootの `.mcp.json` にstdio serverとして追加します。

```json
{
  "mcpServers": {
    "agent-personal-vault": {
      "type": "stdio",
      "command": "apv-mcp",
      "args": ["--store", "/absolute/path/to/vault.json"]
    }
  }
}
```

新しいClaude Code sessionを起動し、初回promptでproject-scoped serverを承認します。接続状態は `/mcp` で確認します。

Claude Codeの権限モードによっては、server承認に加えてMCP toolの実行許可が必要です。特に非対話実行や `dontAsk` 相当の制限モードでは、次のtool名を許可してから試してください。

```text
mcp__agent-personal-vault__apv_context
mcp__agent-personal-vault__apv_request_consent
```

この2つはraw値を返さないonboarding用toolです。raw値の取得はMCPではなく、人間承認後のCLI `get` で行います。

## Generic Stdio MCP Client

stdio serverとして次を起動する設定にします。

```text
command: apv-mcp
args:
  - --store
  - /absolute/path/to/vault.json
```

クライアントが `env` や `cwd` を指定できる場合でも、最初はstore pathを明示するほうが安全です。

## Raw-Free Tool Order

初回利用では、この順番にします。

1. `apv.context` を呼ぶ。`task` にはraw値を含めない。
2. `planning_hints.matched_hints[].candidate_keys` で必要候補keyを見る。
3. raw値が必要な場合だけ、`apv.request_consent` で1 keyを要求する。
4. 人間が `apv-gui --store /absolute/path/to/vault.json --open` またはhuman-operated CLIで承認/拒否する。AIエージェント自身に承認コマンドを実行させない。
5. 承認後、人間の承認操作が一度だけ表示したconsent idを使い、CLIで `agent-personal-vault --store /absolute/path/to/vault.json get <KEY> --purpose local_draft --consent-id "<token>"` を実行する。requestと取得には同じexact purposeを使う。`consent list` はtokenを `c_[redacted]` として表示するため、GUIを閉じた場合やconsent idを失った場合は復元できない。新しいrequestを作成し、もう一度承認する。
6. `agent-personal-vault --store /absolute/path/to/vault.json audit summary` または `audit tail` でrawなしの利用履歴を確認する。

MCPには `get`、`env`、`set`、`unset`、外部送信、フォーム送信、メール送信、repository操作のtoolはありません。`apv.request_consent` もraw値を返しません。

MCP stdio server自体は認証layerを持ちません。ローカルのMCP client / process境界を信頼する設計です。consent tokenは人間承認の受け渡し用であり、MCPの認証・認可credentialではありません。

保存storeは既定では平文JSONです。backup、cloud sync、snapshot、手動コピーに残る可能性があるため、同期・共有されるstore pathは避け、実データを扱う場合はoptional encryptionや端末側の保護を検討してください。

`audit summary` と `audit tail` はraw-free metadataの確認用です。改ざん不能・署名済み・外部保全済みの監査証跡ではなく、同じOSユーザー権限や侵害済み端末では編集・削除され得ます。

## Troubleshooting

| Symptom | Check |
|---|---|
| `python3 -m pip install -e .` がexternally managed environmentで失敗する | `python3 -m venv .venv` と `. .venv/bin/activate` を先に実行してからinstallする |
| MCP serverが起動しない | `apv-mcp --store /absolute/path/to/vault.json` をterminalで直接実行し、command not foundやPython import errorを確認する |
| clientにserverが出ない | clientを完全に再起動し、設定ファイルの場所とJSON/TOML構文を確認する |
| `apv.context` がstoreを読めない | store pathが絶対パスか、CLIで `agent-personal-vault --store /absolute/path/to/vault.json check` が通るか確認する |
| `apv.request_consent` がkeyを拒否する | `apv.context` の候補keyか、`agent-personal-vault schema` のkeyを使う。`FULL_NAME` などのderived keyも利用可能 |
| raw値が返らない | 正常です。MCPはraw値を返しません。GUI/CLIで承認後、CLI `get` を使います |
| GUIにpending requestがない | MCP clientとGUIが同じstore pathを見ているか確認する |
| auditにraw値が出るのが心配 | `audit summary` と `audit tail` はraw値やfree-form purposeを意図的に記録しません。`--purpose`は固定reason codeまたは`[redacted]`として保存されますが、入力自体にもraw値を書かないでください |

## References

- Codex MCP configuration: <https://developers.openai.com/codex/mcp>
- Codex config reference: <https://developers.openai.com/codex/config-reference>
- MCP local server connection guide: <https://modelcontextprotocol.io/docs/develop/connect-local-servers>
- Claude Code MCP setup: <https://code.claude.com/docs/en/mcp-quickstart>
