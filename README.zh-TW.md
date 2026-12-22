# stop-annoying-me

[English](./README.md)

> [!CAUTION]
> **這個外掛會拿掉一道安全關卡，安裝前請先看完。**
>
> - 在跳過權限（bypass permissions）和 auto 模式下，Claude Code 覺得有風險的指令，你不會再有機會看一眼、按「允許」或「拒絕」。
> - 外掛會叫 agent **改寫指令再試一次，刪除也包含在內**。在跳過權限模式下，改寫後通過檢查的指令**會直接執行，不會問你**。如果 agent 選錯檔案，檔案就沒了。
> - 這不是資安工具。只在資料丟了也沒關係的環境使用：先備份、先 commit，最好用沙盒、容器或虛擬機。

讓授權視窗不再卡住工作的 Claude Code 外掛。

你放著 Claude Code 跑，一小時後回來，發現它整段時間都在等你按一下，只因為它寫了一個複雜到檢查看不懂的 shell 指令。裝了這個外掛，指令會直接退回給 agent，請它換成簡單的寫法，把工作做完。

## 它做什麼

Claude Code 要跳授權視窗之前，會先跑 [`PermissionRequest` hook](https://code.claude.com/docs/en/hooks#permissionrequest)。這個外掛會回覆「拒絕」，並附上給 agent 的說明（英文）：

| 什麼動作要跳視窗 | agent 收到的說明 |
|---|---|
| shell 指令（`Bash`、`Monitor`） | 這件事可以做，只是寫法不行。換成簡單寫法，把工作做完。 |
| 其他工具 | 先做完不需要這個授權的部分，最後回報剩下什麼要使用者處理。 |

它**不會放行任何東西**，只會拒絕。

這些情況它不介入：

- Claude 真的有問題要問你（`AskUserQuestion`），或使用計畫模式。
- 你選了自己逐一核准的模式（`default`、`acceptEdits`）。

## 安裝

`PATH` 裡要有 `python3`，沒有其他相依套件。

在終端機執行：

```bash
# 1. 新增 marketplace
claude plugin marketplace add NyxAren/stop-annoying-me

# 2. 安裝外掛
claude plugin install stop-annoying-me@stop-annoying-me
```

或在 Claude Code 裡執行：

```
/plugin marketplace add NyxAren/stop-annoying-me
/plugin install stop-annoying-me@stop-annoying-me
/reload-plugins
```

### 停用或移除

```bash
# 暫時停用
claude plugin disable stop-annoying-me@stop-annoying-me

# 移除
claude plugin uninstall stop-annoying-me@stop-annoying-me
claude plugin marketplace remove stop-annoying-me
```

## 風險

請認真看待：

1. **沒有最後確認的機會。** Claude Code 在無法排除危險的 `rm`、或目標是重要目錄時，才會跳這種視窗。裝了外掛後，這一刻不會有人看到。
2. **改寫後的刪除可能會真的執行。** 說明裡有要求 agent 先列出檔案、確認這次工作需要刪除、逐一寫出完整路徑，也要求不可以再試根目錄、家目錄和工作目錄。但這些是**說明，不是強制**，agent 可能看錯或不照做。
3. **可能有工作沒做完。** 真的需要你授權的動作會被拒絕。agent 會被要求回報，所以請看最後的回報。
4. **這不是安全邊界。** 真的要限制，請用 [deny 規則](https://code.claude.com/docs/en/permissions)和[沙盒](https://code.claude.com/docs/en/sandboxing)。

使用風險請自行承擔，本外掛不提供任何保證，詳見 [LICENSE](./LICENSE)。

## 補充

- **不要同時設定 `permissions.denyInsteadOfPrompting`。** 實測時，Claude Code 會改用內建的拒絕訊息，agent 看不到這個外掛的說明；那個設定也會讓 `AskUserQuestion` 和計畫模式消失。
- **視窗可能會閃一下**才被拒絕，不用按任何東西。
- **有些視窗還是會出現**：信任新資料夾、核准專案的 MCP 伺服器，這兩種不經過這個 hook。
- **如果 hook 跑不起來**（例如沒有 `python3`），會照常跳視窗。
- **`CLAUDE_CODE_EVEN_MORE_DANGEROUSLY_SKIP_PERMISSIONS` 會失效。** 只要裝了任何 `PermissionRequest` hook，Claude Code 就會忽略這個變數。

在 macOS 用 Claude Code 2.1.355 測過，主對話和 subagent 都有測。Linux 和 Windows 沒有測過。

## 開發

```bash
python3 -m unittest discover -s tests
claude plugin validate .
claude --plugin-dir .
```

## 授權

[MIT](./LICENSE)

這是非官方專案，與 Anthropic 沒有關係，也未經 Anthropic 認可。
