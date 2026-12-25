const vscode = require('vscode');
const path = require('path');
const os = require('os');

const SCRIPTS = path.join(os.homedir(), 'Learning/a_scripts');
const quote = (s) => `'${String(s).replace(/'/g, `'\\''`)}'`;

function targetFile(uri) {
  const target = uri || (vscode.window.activeTextEditor && vscode.window.activeTextEditor.document.uri);
  if (!target) {
    vscode.window.showErrorMessage('没有选中的文件');
    return null;
  }
  const filePath = target.fsPath;
  const base = path.basename(filePath);
  const match = base.match(/^(\d+(?:\.\d+)*)_/);
  if (!match) {
    vscode.window.showErrorMessage(`文件名没有节号前缀: ${base}`);
    return null;
  }
  return { filePath, base, chapterId: match[1], dir: path.dirname(filePath) };
}

function runInTerminal(name, command) {
  // Reuse the same-named terminal instead of opening a new one
  // every time; only create it when none is open.
  let terminal = vscode.window.terminals.find(
    (t) => t.name === name && !t.exitStatus);
  if (!terminal) terminal = vscode.window.createTerminal(name);
  terminal.show();
  terminal.sendText(command);
}

function activate(context) {
  const fileUuid = (fsPath) => {
    // .md uuid at the end (after 教材名称), .cpp at the start:
    // check both ends.
    try {
      const fs = require('fs');
      const fd = fs.openSync(fsPath, 'r');
      const size = fs.fstatSync(fd).size;
      const head = Buffer.alloc(512);
      const hn = fs.readSync(fd, head, 0, 512, 0);
      const tailLen = Math.min(4096, size);
      const tail = Buffer.alloc(tailLen);
      const tn = fs.readSync(fd, tail, 0, tailLen, size - tailLen);
      fs.closeSync(fd);
      const m = tail.toString('utf8', 0, tn).match(/uuid: ([0-9a-f-]{36})/) ||
        head.toString('utf8', 0, hn).match(/uuid: ([0-9a-f-]{36})/);
      return m ? m[1] : null;
    } catch { return null; }
  };
  // Only show textbook menus in a textbook workspace: one that
  // contains a 00_大纲.md / 0_大纲.md / 0_CONTENTS.md under the root.
  const updateContext = async () => {
    const found = await vscode.workspace.findFiles(
      '**/{00_大纲.md,0_大纲.md,0_CONTENTS.md}', '**/node_modules/**', 1);
    vscode.commands.executeCommand(
      'setContext', 'textbook.isTextbookWorkspace', found.length > 0);
  };
  updateContext();
  context.subscriptions.push(
    vscode.workspace.onDidChangeWorkspaceFolders(updateContext));

  context.subscriptions.push(
    // 拆分该文件 -> sc (tb/tb_split_chapter.py)
    vscode.commands.registerCommand('textbook.splitFile', (uri) => {
      const t = targetFile(uri);
      if (!t) return;
      runInTerminal('拆分该文件',
        `python3 ${quote(path.join(SCRIPTS, 'textbook/tb_split_chapter.py'))} ${t.chapterId} --root ${quote(t.dir)}`);
    }),

    // 删除选中节 -> dc (tb/tb_delete_chapter.py + cf); supports multi-select.
    // Runs via child_process, not a terminal command line, so long path
    // lists cannot break shell quoting.
    vscode.commands.registerCommand('textbook.deleteChapter', async (uri, selected) => {
      const uris = (selected && selected.length ? selected : [uri]).filter(Boolean);
      if (!uris.length) return;
      const names = uris.map(u => path.basename(u.fsPath)).join(', ');
      const choice = await vscode.window.showWarningMessage(
        `删除选中的 ${uris.length} 节：${names}？`, { modal: true }, '删除');
      if (choice !== '删除') return;
      const { execFile } = require('child_process');
      const output = vscode.window.createOutputChannel('删除选中节');
      output.show(true);
      const run = (script, args, cwd) => new Promise((resolve) => {
        execFile('python3', [path.join(SCRIPTS, script), ...args],
          { cwd }, (error, stdout, stderr) => {
            if (stdout) output.append(stdout);
            if (stderr) output.append(stderr);
            if (error) output.appendLine(`错误: ${error.message}`);
            resolve(!error);
          });
      });
      const dir = path.dirname(uris[0].fsPath);
      for (const u of uris) {
        await run('textbook/tb_delete_chapter.py', [u.fsPath, '--force'], dir);
      }
      await run('textbook/tb_check_folders.py', [], dir);
      await run('textbook/tb_check_links.py', [], dir);
      output.appendLine('完成。');
    })
  );
  // 移动这一组小节 -> mc (tb/tb_move_chapters.py + cf), two-step:
  // mark selected files/dirs, then right-click target directory.
  let pendingMove = null;
  const numberOf = (p) => {
    const m = path.basename(p).match(/^(\d+(?:\.\d+)*)_/);
    return m ? m[1] : null;
  };
  context.subscriptions.push(
    vscode.commands.registerCommand('textbook.markMove', (uri, selected) => {
      const uris = (selected && selected.length ? selected : [uri]).filter(Boolean);
      const items = uris.map(u => ({ fsPath: u.fsPath, number: numberOf(u.fsPath) }))
                        .filter(x => x.number);
      if (!items.length) {
        vscode.window.showErrorMessage('选中的文件/目录没有节号前缀');
        return;
      }
      items.sort((a, b) => a.number.localeCompare(b.number, undefined, { numeric: true }));
      pendingMove = items;
      vscode.commands.executeCommand('setContext', 'textbook.hasPendingMove', true);
      vscode.window.showInformationMessage(
        `已标记 ${items.length} 个小节 (${items.map(x => x.number).join(', ')})，到目标目录右键「移动到这里」`);
    }),
    vscode.commands.registerCommand('textbook.moveHere', async (uri) => {
      if (!pendingMove || !pendingMove.length) {
        vscode.window.showErrorMessage('先选中一组小节，右键「移动这一组小节」');
        return;
      }
      if (!uri) return;
      const fs = require('fs');
      let targetPath = uri.fsPath;
      if (!fs.statSync(targetPath).isDirectory()) targetPath = path.dirname(targetPath);
      const targetNumber = numberOf(targetPath);
      if (!targetNumber) {
        vscode.window.showErrorMessage(`目标目录没有节号前缀: ${path.basename(targetPath)}`);
        return;
      }
      const names = pendingMove.map(x => path.basename(x.fsPath)).join(', ');
      const choice = await vscode.window.showWarningMessage(
        `把 ${names} 移动到 ${path.basename(targetPath)}？`, { modal: true }, '移动');
      if (choice !== '移动') return;
      const workspace = vscode.workspace.workspaceFolders &&
        vscode.workspace.workspaceFolders[0].uri.fsPath;
      const root = workspace || path.dirname(pendingMove[0].fsPath);
      const moves = pendingMove.map(x =>
        `python3 ${quote(path.join(SCRIPTS, 'textbook/tb_move_chapters.py'))} ${x.number} ${targetNumber} --force`).join(' && ');
      pendingMove = null;
      vscode.commands.executeCommand('setContext', 'textbook.hasPendingMove', false);
      runInTerminal('移动小节',
        `cd ${quote(root)} && ${moves} && python3 ${quote(path.join(SCRIPTS, 'textbook/tb_check_folders.py'))} && python3 ${quote(path.join(SCRIPTS, 'textbook/tb_check_links.py'))}`);
    })
  );

  // 在此节前/后插入新节 -> ic (tb/tb_insert_chapter.py + cf)
  const insertRelative = async (uri, offset) => {
    const t = targetFile(uri);
    if (!t) return;
    const parts = t.chapterId.split('.');
    const last = parseInt(parts[parts.length - 1], 10) + offset;
    const width = parts[parts.length - 1].length;
    parts[parts.length - 1] = String(last).padStart(width, '0');
    const number = parts.join('.');
    const title = await vscode.window.showInputBox({
      prompt: `在 ${number} 插入新节，输入题目`,
      placeHolder: '例如: 新的题目',
    });
    if (!title || !title.trim()) return;
    const fs = require('fs');
    const dir = fs.statSync(t.filePath).isDirectory()
      ? path.dirname(t.filePath) : t.dir;
    runInTerminal('插入新节',
      `cd ${quote(dir)} && python3 ${quote(path.join(SCRIPTS, 'textbook/tb_insert_chapter.py'))} ${number} ${quote(title.trim())} && python3 ${quote(path.join(SCRIPTS, 'textbook/tb_check_folders.py'))} && python3 ${quote(path.join(SCRIPTS, 'textbook/tb_check_links.py'))}`);
  };
  context.subscriptions.push(
    vscode.commands.registerCommand('textbook.insertBefore', (uri) => insertRelative(uri, 0)),
    vscode.commands.registerCommand('textbook.insertAfter', (uri) => insertRelative(uri, 1))
  );

  // Auto-cc: when a .md file inside a textbook is saved, rebuild
  // that book's navigation (tb/tb_check_links.py). Works for any
  // textbook opened in VS Code; no per-book watch task needed.
  // The book root is found by walking up from the saved file to the
  // directory containing 00_大纲.md / 0_大纲.md / 0_CONTENTS.md.
  const fs = require('fs');
  const { execFile } = require('child_process');
  // Output channels are created lazily on first actual run, so a
  // non-textbook window never shows 'cc 自动导航' (same for scp).
  let ccOutput = null;
  const getCcOutput = () => ccOutput ??=
    vscode.window.createOutputChannel('cc 自动导航');
  let ccTimer = null;
  let ccRunning = false;
  let ccQueuedRoot = null;
  let ccCooldownUntil = 0;

  const findBookRoot = (filePath) => {
    let dir = path.dirname(filePath);
    while (true) {
      if (fs.existsSync(path.join(dir, '00_大纲.md')) ||
          fs.existsSync(path.join(dir, '0_大纲.md')) ||
          fs.existsSync(path.join(dir, '0_CONTENTS.md'))) {
        return dir;
      }
      const parent = path.dirname(dir);
      if (parent === dir) return null;
      dir = parent;
    }
  };

  const runCc = (root, file) => {
    if (ccRunning) { ccQueuedRoot = [root, file]; return; }
    ccRunning = true;
    const stamp = new Date().toTimeString().slice(0, 8);
    getCcOutput().appendLine(
      `[${stamp}] running cc : ${file || root}`);
    const ccArgs = [path.join(SCRIPTS, 'textbook/tb_check_links.py'), root];
    if (file) ccArgs.push('--file', file);
    execFile('python3', ccArgs,
      (error, stdout, stderr) => {
        if (stdout) getCcOutput().append(stdout);
        if (stderr) getCcOutput().append(stderr);
        if (error) getCcOutput().appendLine(`错误: ${error.message}`);
        ccRunning = false;
        ccCooldownUntil = Date.now() + 500;
        if (ccQueuedRoot) {
          const [nextRoot, nextFile] = ccQueuedRoot;
          ccQueuedRoot = null;
          runCc(nextRoot, nextFile);
        }
      });
  };

  context.subscriptions.push(
    vscode.workspace.onDidSaveTextDocument((doc) => {
      if (!doc.fileName.endsWith('.md')) return;
      if (doc.fileName.includes(`${path.sep}.removed${path.sep}`) ||
          doc.fileName.includes(`${path.sep}.original${path.sep}`)) return;
      if (Date.now() < ccCooldownUntil) return;
      const root = findBookRoot(doc.fileName);
      if (!root) return;
      // Only the just-saved file, not the whole book.
      clearTimeout(ccTimer);
      const savedFile = doc.fileName;
      ccTimer = setTimeout(() => runCc(root, savedFile), 200);
    })
  );

  // Auto-scp: when a .cpp file in a C++ project (CMakeLists.txt at
  // the root, sources under codes/) is saved or created, run scp on
  // that one file. Lives in the extension, so no per-project watch
  // task and no terminal that VS Code can recycle.
  const SCP = path.join(os.homedir(),
    'Library/Mobile Documents/com~apple~CloudDocs/fanhua/python/sync_cpp_proj.py');
  let scpOutput = null;
  const getScpOutput = () => scpOutput ??=
    vscode.window.createOutputChannel('scp 自动同步');
  let scpTimer = null;
  let scpRunning = false;
  const scpPending = new Set();
  let scpCooldownUntil = 0;

  const findCppProject = (filePath) => {
    let dir = path.dirname(filePath);
    while (true) {
      if (fs.existsSync(path.join(dir, 'CMakeLists.txt')) &&
          fs.existsSync(path.join(dir, 'codes'))) {
        return dir;
      }
      const parent = path.dirname(dir);
      if (parent === dir) return null;
      dir = parent;
    }
  };

  const runScp = () => {
    if (scpRunning || !scpPending.size) return;
    const files = [...scpPending];
    scpPending.clear();
    scpRunning = true;
    const stamp = new Date().toTimeString().slice(0, 8);
    getScpOutput().appendLine(
      `[${stamp}] running scp : ${files.map(f => path.basename(f)).join(', ')}`);
    const root = findCppProject(files[0]);
    execFile('python3', [SCP, ...files], { cwd: root || undefined },
      (error, stdout, stderr) => {
        if (stdout) getScpOutput().append(stdout);
        if (stderr) getScpOutput().append(stderr);
        if (error) getScpOutput().appendLine(`错误: ${error.message}`);
        scpRunning = false;
        scpCooldownUntil = Date.now() + 2000;
        // C++ dashboard: one incremental record per saved file.
        for (const f of files) {
          execFile('python3',
            [path.join(os.homedir(), 'Learning/a_scripts/dashboard/dash_scan.py'), f],
            () => refreshMetaDashboard());
        }
        runScp();
      });
  };

  const queueScp = (filePath, delay) => {
    if (!filePath.endsWith('.cpp')) return;
    if (Date.now() < scpCooldownUntil) return;
    const root = findCppProject(filePath);
    if (!root) return;
    if (!filePath.startsWith(path.join(root, 'codes') + path.sep)) return;
    scpPending.add(filePath);
    clearTimeout(scpTimer);
    scpTimer = setTimeout(runScp, delay);
  };

  context.subscriptions.push(
    vscode.workspace.onDidSaveTextDocument((doc) => queueScp(doc.fileName, 500)),
    vscode.workspace.onDidCreateFiles((event) => {
      for (const uri of event.files) queueScp(uri.fsPath, 100);
    }),
    vscode.workspace.onDidDeleteFiles((event) => {
      for (const uri of event.files) {
        if (!uri.fsPath.endsWith('.cpp')) continue;
        const root = findCppProject(uri.fsPath);
        if (!root) continue;
        const stamp = new Date().toTimeString().slice(0, 8);
        getScpOutput().appendLine(`[${stamp}] file deleted : ${path.basename(uri.fsPath)}`);
        execFile('python3', [SCP, '--refresh-main'], { cwd: root },
          (error, stdout, stderr) => {
            if (stdout) getScpOutput().append(stdout);
            if (stderr) getScpOutput().append(stderr);
            if (error) getScpOutput().appendLine(`错误: ${error.message}`);
            scpCooldownUntil = Date.now() + 2000;
          });
      }
    })
  );

  // Auto-cf: when a new .md file is created inside a textbook,
  // renumber (tb/tb_check_folders.py) and rebuild navigation (cc).
  let cfTimer = null;
  const runCf = (root) => {
    const stamp = new Date().toTimeString().slice(0, 8);
    getCcOutput().appendLine(`[${stamp}] new file, running cf : ${root}`);
    execFile('python3',
      [path.join(SCRIPTS, 'textbook/tb_check_folders.py')],
      { cwd: root },
      (error, stdout, stderr) => {
        if (stdout) getCcOutput().append(stdout);
        if (stderr) getCcOutput().append(stderr);
        if (error) getCcOutput().appendLine(`错误: ${error.message}`);
        runCc(root);
      });
  };
  context.subscriptions.push(
    vscode.workspace.onDidCreateFiles((event) => {
      for (const uri of event.files) {
        if (!uri.fsPath.endsWith('.md')) continue;
        if (uri.fsPath.includes(`${path.sep}.removed${path.sep}`) ||
            uri.fsPath.includes(`${path.sep}.original${path.sep}`)) continue;
        const root = findBookRoot(uri.fsPath);
        if (!root) continue;
        clearTimeout(cfTimer);
        cfTimer = setTimeout(() => runCf(root), 500);
      }
    })
  );

  // Meta dashboard: refresh the dashboard-of-dashboards list.
  const refreshMetaDashboard = () => {
    execFile('python3',
      [path.join(os.homedir(), 'Learning/a_scripts/dashboard/dash_scan.py')],
      () => {});
  };

  // Auto-dashboard: saving any .md under 0_textbooks refreshes
  // dashboard/data.js via scripts/dash_scan_textbooks.py.
  let dashTimer = null;
  context.subscriptions.push(
    vscode.workspace.onDidSaveTextDocument((doc) => {
      const f = doc.uri.fsPath;
      if (!f.endsWith('.md')) return;
      const marker = `${path.sep}0_textbooks${path.sep}`;
      const i = f.indexOf(marker);
      if (i < 0) return;
      const root = f.slice(0, i + marker.length - 1);
      clearTimeout(dashTimer);
      dashTimer = setTimeout(() => {
        execFile('python3',
          [path.join(os.homedir(), 'Learning/a_scripts/dashboard/dash_scan.py'), f],
          { cwd: root },
          (error, stdout, stderr) => {
            const stamp = new Date().toTimeString().slice(0, 8);
            if (stdout) getCcOutput().appendLine(`[${stamp}] dashboard: ${stdout.trim()}`);
            if (error) getCcOutput().appendLine(`[${stamp}] dashboard 错误: ${error.message}`);
            refreshMetaDashboard();
          });
      }, 1500);
    })
  );

  // 自己新建的文件加入仪表盘（拆分产生的不走这里，另有排除名单）。
  context.subscriptions.push(
    vscode.workspace.onDidCreateFiles((event) => {
      for (const uri of event.files) {
        const f = uri.fsPath;
        if (!f.endsWith('.md')) continue;
        const marker = `${path.sep}0_textbooks${path.sep}`;
        const i = f.indexOf(marker);
        if (i < 0) continue;
        const root = f.slice(0, i + marker.length - 1);
        setTimeout(() => execFile('python3',
          [path.join(os.homedir(), 'Learning/a_scripts/dashboard/dash_scan.py'), f],
          { cwd: root }, () => refreshMetaDashboard()), 2000);
      }
    })
  );

  // Exercises dashboard: saving any file under ~/Learning/1_exercises adds
  // one incremental record to ~/Learning/c_dashboards/exercises/data.js.
  let exTimer = null;
  const exPending = new Set();
  context.subscriptions.push(
    vscode.workspace.onDidSaveTextDocument((doc) => {
      const f = doc.uri.fsPath;
      const exRoot = path.join(os.homedir(), 'Learning/1_exercises');
      if (!f.startsWith(exRoot + path.sep)) return;
      if (f.includes(`${path.sep}dashboard${path.sep}`)) return;
      exPending.add(f);
      clearTimeout(exTimer);
      exTimer = setTimeout(() => {
        for (const file of exPending) {
          execFile('python3',
            [path.join(os.homedir(), 'Learning/a_scripts/dashboard/dash_scan.py'), file],
            () => refreshMetaDashboard());
        }
        exPending.clear();
      }, 1500);
    })
  );

  // Python dashboard: saving under ~/Learning/1_exercises/3_python adds one
  // incremental record to its dashboard/data.js.
  let pyTimer = null;
  const pyPending = new Set();
  context.subscriptions.push(
    vscode.workspace.onDidSaveTextDocument((doc) => {
      const f = doc.uri.fsPath;
      const pyRoot = path.join(os.homedir(), 'Learning/1_exercises/3_python');
      if (!f.startsWith(pyRoot + path.sep)) return;
      if (f.includes(`${path.sep}dashboard${path.sep}`)) return;
      pyPending.add(f);
      clearTimeout(pyTimer);
      pyTimer = setTimeout(() => {
        for (const file of pyPending) {
          execFile('python3',
            [path.join(os.homedir(), 'Learning/a_scripts/dashboard/dash_scan.py'), file],
            () => {});
        }
        pyPending.clear();
      }, 1500);
    })
  );

  // 打开/切到文件也算最近学习：更新对应仪表盘记录的时间。
  const openedAt = new Map();
  const noteOpened = (doc) => {
    if (!doc || doc.uri.scheme !== 'file') return;
    const f = doc.uri.fsPath;
    const now = Date.now();
    if (now - (openedAt.get(f) || 0) < 60000) return;
    openedAt.set(f, now);
    const home = os.homedir();
    const jobs = [];
    if (f.endsWith('.md') && f.includes(`${path.sep}0_textbooks${path.sep}`)) {
      const root = f.slice(0, f.indexOf(`${path.sep}0_textbooks${path.sep}`) +
        '0_textbooks'.length + 1);
      jobs.push(path.join(os.homedir(), 'Learning/a_scripts/dashboard/dash_scan.py'));
    }
    if (f.startsWith(path.join(home, 'Learning/1_exercises') + path.sep) ||
        f.startsWith(path.join(home, 'Learning/1_exercises') + path.sep)) {
      jobs.push(path.join(home, 'Learning/a_scripts/dashboard/dash_scan.py'));
      if (f.endsWith('.cpp')) {
        jobs.push(path.join(home,
          'Learning/a_scripts/dashboard/dash_scan.py'));
      }
      if (f.includes(`${path.sep}3_python${path.sep}`)) {
        jobs.push(path.join(home,
          'Learning/a_scripts/dashboard/dash_scan.py'));
      }
    }
    for (const script of jobs) {
      execFile('python3', [script, f, '--opened'], () => {});
    }
    if (jobs.length) refreshMetaDashboard();
  };
  // 停留至少 10 秒才算阅读：切走就取消计时，满 10 秒才记录。
  let dwellTimer = null;
  const startDwell = (editor) => {
    if (dwellTimer) { clearTimeout(dwellTimer); dwellTimer = null; }
    if (!editor || editor.document.uri.scheme !== 'file') return;
    const doc = editor.document;
    dwellTimer = setTimeout(() => {
      dwellTimer = null;
      const active = vscode.window.activeTextEditor;
      if (active && active.document === doc) noteOpened(doc);
    }, 10000);
  };
  context.subscriptions.push(
    vscode.window.onDidChangeActiveTextEditor(startDwell)
  );
  startDwell(vscode.window.activeTextEditor);

  // 小灯泡（Code Action）菜单：选中文字时提供改为 Tip。
  context.subscriptions.push(
    vscode.languages.registerCodeActionsProvider(
      { language: 'markdown' },
      {
        provideCodeActions(document, range) {
          if (range.isEmpty) return [];
          const makeTip = new vscode.CodeAction(
            '把选中内容改为Tip', vscode.CodeActionKind.QuickFix);
          makeTip.command = {
            command: 'textbook.makeTip',
            title: '把选中内容改为Tip',
          };
          const addToRecitation = new vscode.CodeAction(
            '加入记忆本', vscode.CodeActionKind.QuickFix);
          addToRecitation.command = {
            command: 'textbook.addToRecitation',
            title: '加入记忆本',
          };
          const callouts = ['Note', 'Warning', 'Important', 'Caution']
            .map((name) => {
              const action = new vscode.CodeAction(
                `把选中内容改为${name}`, vscode.CodeActionKind.QuickFix);
              action.command = {
                command: 'textbook.makeCallout',
                title: `把选中内容改为${name}`,
                arguments: [name.toLowerCase()],
              };
              return action;
            });
          return [makeTip, addToRecitation, ...callouts];
        },
      },
      { providedCodeActionKinds: [vscode.CodeActionKind.QuickFix] })
  );

  // 把选中内容改为 Tip/Note/Warning/Important/Caution:
  // wrap the selected lines in a > [!type] callout. If the selection
  // already is a callout, only its type line is changed.
  const makeCallout = async (type) => {
    const editor = vscode.window.activeTextEditor;
    if (!editor || editor.selection.isEmpty) {
      vscode.window.showErrorMessage('先选中一段文字');
      return;
    }
    const sel = editor.selection;
    const startLine = sel.start.line;
    // A selection ending at column 0 does not include that last line.
    let endLine = sel.end.line;
    if (sel.end.character === 0 && endLine > startLine) endLine--;
    const range = new vscode.Range(
      startLine, 0,
      endLine, editor.document.lineAt(endLine).text.length);
    let lines = editor.document.getText(range).split('\n');
    const existing = lines[0].trim().match(/^>\s*\[!(\w+)\]/i);
    if (existing) {
      if (existing[1].toLowerCase() === type) {
        vscode.window.showInformationMessage(`选中内容已经是 ${type} 了`);
        return;
      }
      lines = lines.slice(1);
    }
    const body = lines.map((line) => {
      const bare = line.replace(/^>\s?/, '');
      return bare ? `> ${bare}` : '>';
    });
    const callout = [`> [!${type}]`, ...body].join('\n');
    const ok = await editor.edit((b) => b.replace(range, callout));
    if (!ok) vscode.window.showErrorMessage(`改为 ${type} 失败`);
  };
  context.subscriptions.push(
    vscode.commands.registerCommand('textbook.makeTip', () => makeCallout('tip')),
    vscode.commands.registerCommand('textbook.makeCallout', (type) => makeCallout(type))
  );

  // 加入记忆本: selected text -> recitation/<课程>/<部分>.md
  context.subscriptions.push(
    vscode.commands.registerCommand('textbook.addToRecitation', async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor || editor.selection.isEmpty) {
        vscode.window.showErrorMessage('请先选中文字');
        return;
      }
      const fs = require('fs');
      const { execFile } = require('child_process');
      const text = editor.document.getText(editor.selection).trim();
      const file = editor.document.uri.fsPath;
      const marker = `${path.sep}0_textbooks${path.sep}`;
      const i = file.indexOf(marker);
      const root = i >= 0 ? file.slice(0, i + marker.length - 1)
                          : path.join(os.homedir(), 'Learning/0_textbooks');
      const recitation = path.join(root, '0tg_recitation', '0t_recitation');
      const source = i >= 0 ? file.slice(i + marker.length) : '';
      const dirs = (p) => fs.existsSync(p)
        ? fs.readdirSync(p, { withFileTypes: true })
            .filter(d => d.isDirectory()).map(d => d.name).sort()
        : [];
      const nextNum = (names) => names.reduce((m, n) => {
        const v = parseInt(n, 10); return isNaN(v) ? m : Math.max(m, v);
      }, 0) + 1;

      // 1) 自动选课程：按源文件所属的组/书对应短汉语课程名
      const COURSE_BY_GROUP = {
        '1tg_cpp': 'C++',
        '2tg_low_latency': '低延迟',
        '3tg_database': '数据库',
        '4tg_operating_system': '操作系统',
        '5tg_distributed_system': '分布式系统',
        '6tg_software_engineering': '软件工程',
        '7tg_python': 'Python',
        '8tg_algorithms': '算法',
      };
      const COURSE_BY_BOOK = {
        '3t_design_patterns': '设计模式',
      };
      const parts = source.split(path.sep);
      const courseName = COURSE_BY_BOOK[parts[1]] || COURSE_BY_GROUP[parts[0]] || '其他';
      // 课程目录名：组号一位 + 书号一位 + 短名，如 6tg 的 3t 设计模式 -> 63_设计模式
      const groupDigit = (parts[0] || '').match(/^\d/)?.[0] || '0';
      const bookDigit = (parts[1] || '').match(/^\d/)?.[0] || '0';
      const chapters = dirs(recitation);
      let chapter = chapters.find(c =>
        c.split('_').slice(1).join('_').toLowerCase() === courseName.toLowerCase() ||
        (courseName === 'C++' && /cpp/i.test(c)));
      if (!chapter) chapter = `${groupDigit}${bookDigit}_${courseName}`;

      // 2) 自动选部分：取当前文件所在目录名（去掉编号前缀）
      const chapterDir = path.join(recitation, chapter);
      const sections = fs.existsSync(chapterDir)
        ? fs.readdirSync(chapterDir)
            .filter(f => f.endsWith('.md') && !f.endsWith('_介绍.md')).sort()
        : [];
      const partName = path.basename(path.dirname(file))
        .replace(/^[\d.]+_/, '');
      let section = sections.find(s => s.replace(/^[\d.]+_/, '') === partName + '.md');
      if (!section) {
        const cnum = chapter.split('_')[0];
        section = `${cnum}.${nextNum(sections.map(s => s.split('.')[1] || '0'))}_${partName}.md`;
      }

      // 3) 卡片标题（问题）
      const firstLine = text.split('\n')[0].replace(/^#+\s*/, '').slice(0, 40);
      const title = await vscode.window.showInputBox(
        { prompt: '卡片标题（问题）', value: firstLine });
      if (!title) return;

      const child = execFile('python3',
        [path.join(SCRIPTS, 'textbook/tb_add_to_recitation.py'),
         '--chapter', chapter, '--section', section,
         '--title', title.trim(), '--source', source],
        { cwd: root },
        (error, stdout, stderr) => {
          if (error) {
            vscode.window.showErrorMessage(`加入记忆本失败: ${stderr || error.message}`);
          } else {
            vscode.window.showInformationMessage(stdout.trim());
            // 回链：在选中文字下方加一条记忆本位置链接（uuid）。
            // 按位置防重复：只看选中段落附近几行，文件别处已有
            // 回链不挡这一段的回链。
            const recFile = path.join(recitation, chapter, section);
            const h = fileUuid(recFile);
            if (!h) return;
            const endLine = editor.selection.end.line;
            const nearFrom = Math.max(0, endLine - 2);
            const nearTo = Math.min(editor.document.lineCount - 1, endLine + 3);
            let nearText = '';
            for (let ln = nearFrom; ln <= nearTo; ln++) {
              nearText += editor.document.lineAt(ln).text + '\n';
            }
            if (!nearText.includes(`@tb:${h}`)) {
              // 回链前后都空一行，已有空行不重复加。
              const doc = editor.document;
              const link =
                `> 🔖 记忆本：[${section.replace(/\.md$/, '')}](@tb:${h})`;
              let insertAt, insertText;
              if (endLine + 1 < doc.lineCount) {
                const prevBlank =
                  doc.lineAt(endLine).text.trim() === '';
                const nextBlank =
                  doc.lineAt(endLine + 1).text.trim() === '';
                insertAt = new vscode.Position(endLine + 1, 0);
                insertText = (prevBlank ? '' : '\n') + link +
                  (nextBlank ? '\n' : '\n\n');
              } else {
                insertAt = doc.lineAt(endLine).range.end;
                insertText = '\n\n' + link + '\n';
              }
              editor.edit((b) => b.insert(insertAt, insertText))
                .then((ok) => {
                  if (!ok) vscode.window.showWarningMessage(
                    '卡片已加入记忆本，但回链插入失败');
                });
            }
          }
        });
      child.stdin.end(text);
    })
  );

  // Dashboard "删除此记录": delete the record from dashboard/data.js
  // only, never delete the file.
  // vscode://huafan.textbook-split/hide-record?path=<relative path>
  context.subscriptions.push(
    vscode.window.registerUriHandler({
      async handleUri(uri) {
        // Every open VS Code window runs this extension and may
        // receive the same URI; only the first one handles it.
        try {
          const fsx = require('fs');
          const lock = require('os').tmpdir() + '/textbook-split-uri.lock';
          const key = uri.toString();
          const now = Date.now();
          let prev = '';
          try { prev = fsx.readFileSync(lock, 'utf8'); } catch {}
          const [prevKey, prevTime] = prev.split('\n');
          if (prevKey === key && now - Number(prevTime) < 3000) return;
          fsx.writeFileSync(lock, key + '\n' + now);
        } catch {}
        if (uri.path === '/regen-dashboards') {
          const { execFile } = require('child_process');
          const jobs = [['Learning/a_scripts/dashboard/dash_scan.py']];
          let i = 0;
          const next = () => {
            if (i >= jobs.length) {
              vscode.window.showInformationMessage('仪表盘总览已重新收集');
              return;
            }
            const [script, ...args] = jobs[i++];
            execFile('python3',
              [path.join(os.homedir(), script), ...args],
              () => next());
          };
          next();
          return;
        }
        if (uri.path === '/scan-dashboard') {
          // The dashboard page itself cannot run programs; it hands
          // off through this URI and the extension (already running
          // inside VS Code) launches python3 for it.
          const kind = new URLSearchParams(uri.query).get('kind');
          const scripts = {
            textbook: 'Learning/a_scripts/dashboard/dash_scan.py',
            cpp: 'Learning/a_scripts/dashboard/dash_scan.py',
            exercises: 'Learning/a_scripts/dashboard/dash_scan.py',
            python: 'Learning/a_scripts/dashboard/dash_scan.py',
          };
          const script = scripts[kind];
          if (!script) return;
          const { execFile } = require('child_process');
          execFile('python3',
            [path.join(os.homedir(), script), '--force'],
            (err, stdout, stderr) => {
              if (err) vscode.window.showErrorMessage(
                `重新扫描失败: ${(stderr || err.message).trim()}`);
              else vscode.window.showInformationMessage(
                '仪表盘已重新扫描，刷新页面即可');
            });
          return;
        }
        if (uri.path === '/open-new') {
          const p = new URLSearchParams(uri.query);
          const root = p.get('root');
          let file = p.get('file');
          const uuid = p.get('uuid');
          if (uuid) {
            const hit = resolveUuid(uuid);
            if (hit) file = hit;
          }
          if (!root) return;
          // 记录的文件被拆分成目录时，改开目录里的介绍文件。
          const fsx = require('fs');
          if (file && !fsx.existsSync(file)) {
            const folder = file.replace(/\.md$/, '');
            try {
              const intro = fsx.readdirSync(folder)
                .find((n) => n.endsWith('_介绍.md'));
              if (intro) file = path.join(folder, intro);
            } catch {}
          }
          const { execFile } = require('child_process');
          const args = ['-n', root];
          if (file) args.push(file);
          execFile('code', args, (err) => {
            if (err) {
              const cli = path.join(path.dirname(process.execPath),
                '../Resources/app/bin/code');
              execFile(cli, args, (err2) => {
                if (err2) vscode.window.showErrorMessage(
                  `打开新窗口失败: ${err2.message}`);
              });
            }
          });
          return;
        }
        if (uri.path === '/open-anchor') {
          // MPE preview link: vscode://huafan.textbook-split/open-anchor?kind=cpp&uuid=...&line=34
          const p = new URLSearchParams(uri.query);
          const uuid = p.get('uuid');
          const line = p.get('line') ? parseInt(p.get('line'), 10) : null;
          if (uuid) await vscode.commands.executeCommand(
            'textbookSplit.openTbLink', uuid, line);
          return;
        }
        if (uri.path !== '/hide-record') return;
        const params = new URLSearchParams(uri.query);
        const rel = params.get('path');
        if (!rel) return;
        const { execFile } = require('child_process');
        const kind = params.get('kind');
        const root = kind === 'cpp'
          ? path.join(os.homedir(), 'Learning/1_exercises/0_cpp')
          : kind === 'exercises'
            ? path.join(os.homedir(), 'Learning/1_exercises')
            : kind === 'python'
              ? path.join(os.homedir(), 'Learning/1_exercises/3_python')
            : path.join(os.homedir(), 'Learning/0_textbooks');
        const script = kind === 'cpp' ? 'dash/dash_delete_cpp_record.py'
          : kind === 'exercises' ? 'dash/dash_delete_exercises_record.py'
          : kind === 'python' ? 'delete_python_record.py'
          : 'dash/dash_delete_record.py';
        execFile('python3',
          [path.join(root, 'scripts', script), rel],
          { cwd: root },
          () => vscode.window.showInformationMessage(`已删除仪表盘记录 ${path.basename(rel)}`));
      }
    })
  );


  // Anchor title format: strip zero padding in the numeric prefix
  // (00 segment dropped, 07 -> 7) and '_' -> space, e.g.
  // 1.2.7.07_虚函数的几个重要规则 -> 1.2.7.7 虚函数的几个重要规则.
  // Used for the QuickPick label and the link title text.
  const anchorDisplayName = (name) => {
    const s = String(name || '');
    const m = s.match(/^([\d.]+)_(.*)$/);
    if (!m) return s.replace(/_/g, ' ');
    const segs = m[1].split('.')
      .map((seg) => seg.replace(/^0+/, ''))
      .filter(Boolean);
    const rest = m[2].replace(/_/g, ' ');
    return segs.length ? `${segs.join('.')} ${rest}` : rest;
  };
  // Link title: transform only numeric-prefixed titles, so cpp
  // filenames keep their underscores.
  const anchorLinkTitle = (name) =>
    /^[\d.]+_/.test(String(name || '')) ? anchorDisplayName(name) : name;
  // Rewrite the title inside an existing anchor link (anchors
  // grabbed before this format change still insert new-style).
  const normalizeAnchorLink = (clip) => String(clip || '').replace(
    /\[([^\]]*)\]\((@(?:tb|cpp):[^)]+)\)/,
    (whole, title, target) => `[${anchorLinkTitle(title)}](${target})`);

  // Anchor file: ~/Learning/a_scripts/vscode_extensions/anchor.txt, up to 10 anchors,
  // newest first, one per line, tab-separated:
  // filename \t line \t title \t link
  // Grabbing writes the link to BOTH clipboard and this file, so
  // copying something else no longer loses the anchor.
  const ANCHOR_FILE = path.join(SCRIPTS, 'vscode_extensions', 'anchor.txt');
  const readAnchors = () => {
    try {
      const fs = require('fs');
      return fs.readFileSync(ANCHOR_FILE, 'utf8').split('\n')
        .filter((l) => l.trim())
        .map((l) => {
          const [file, line, title, link] = l.split('\t');
          return { file, line: line ? parseInt(line, 10) : null, title, link };
        })
        .filter((a) => a.link);
    } catch { return []; }
  };
  const grabAnchor = async (file, line, title, link) => {
    // Clipboard: VS Code API first, macOS pbcopy fallback, then
    // read back to verify (2026-12-24: grab seemed not to copy).
    let copied = false;
    try {
      await vscode.env.clipboard.writeText(link);
      copied = (await vscode.env.clipboard.readText()) === link;
    } catch { copied = false; }
    if (!copied) {
      try {
        require('child_process').execFileSync('/usr/bin/pbcopy', [], { input: link });
        copied = (await vscode.env.clipboard.readText()) === link;
      } catch { copied = false; }
    }
    if (!copied) {
      vscode.window.showWarningMessage(`锚点已存文件，但剪贴板写入失败: ${link}`);
    }
    try {
      const fs = require('fs');
      const clean = (v) => String(v == null ? '' : v).replace(/[\t\n]/g, ' ');
      const rest = readAnchors().filter((a) => a.link !== link);
      const all = [{ file, line, title, link }, ...rest].slice(0, 10);
      fs.mkdirSync(path.dirname(ANCHOR_FILE), { recursive: true });
      fs.writeFileSync(ANCHOR_FILE, all.map((a) =>
        [clean(a.file), a.line || '', clean(a.title), a.link].join('\t')
      ).join('\n') + '\n');
    } catch (e) {
      vscode.window.showWarningMessage(`锚点文件写入失败: ${e.message}`);
    }
    vscode.window.showInformationMessage(`已抓取锚点 ${link}`);
  };
  // Newest anchor of the given kind ('tb' or 'cpp') from the file;
  // fall back to the clipboard when the file has none.
  const latestAnchorLink = async (kind) => {
    const hit = readAnchors().find((a) => a.link.includes(`@${kind}:`));
    if (hit) return hit.link;
    return (await vscode.env.clipboard.readText()).trim();
  };

  // 拷贝该节链接: copy a uuid link [title](@tb:<uuid>).
  context.subscriptions.push(
    vscode.commands.registerCommand('textbookSplit.copySectionLink', async (uri) => {
      if (!uri) return;
      const fs = require('fs');
      let dir = path.dirname(uri.fsPath);
      let root = null;
      while (true) {
        if (fs.existsSync(path.join(dir, '00_大纲.md')) ||
            fs.existsSync(path.join(dir, '0_大纲.md')) ||
            fs.existsSync(path.join(dir, '0_CONTENTS.md'))) { root = dir; break; }
        const parent = path.dirname(dir);
        if (parent === dir) break;
        dir = parent;
      }
      const title = path.basename(uri.fsPath, '.md');
      const uuid = fileUuid(uri.fsPath);
      if (!uuid) {
        vscode.window.showWarningMessage('该文件还没有 uuid，先跑一次 cc');
        return;
      }
      const link = `// [${anchorLinkTitle(title)}](@tb:${uuid})`;
      await grabAnchor(path.basename(uri.fsPath), null, title, link);
    })
  );

  // Uuid index: uuid (first line of each .md/.cpp) -> absolute
  // path, built lazily by walking the textbook and cpp trees once
  // per window. The uuid travels with the file, so renames and
  // moves never break a link.
  let tbIndex = null;
  // New/deleted/renamed files invalidate the cached index.
  context.subscriptions.push(
    vscode.workspace.onDidCreateFiles(() => { tbIndex = null; }),
    vscode.workspace.onDidDeleteFiles(() => { tbIndex = null; }),
    vscode.workspace.onDidRenameFiles(() => { tbIndex = null; })
  );
  const resolveUuid = (uuid, retried = false) => {
    if (!tbIndex) {
      tbIndex = new Map();
      const fs = require('fs');
      const root = path.join(os.homedir(), 'Learning/0_textbooks');
      const walk = (dir) => {
        let entries;
        try { entries = fs.readdirSync(dir, { withFileTypes: true }); }
        catch { return; }
        for (const e of entries) {
          if (e.name.startsWith('.')) continue;
          const full = path.join(dir, e.name);
          if (e.isDirectory()) walk(full);
          else if (e.name.endsWith('.md') || e.name.endsWith('.cpp')) {
            const u = fileUuid(full);
            if (u && !tbIndex.has(u)) tbIndex.set(u, full);
          }
        }
      };
      walk(root);
      walk(path.join(os.homedir(), 'Learning/1_exercises/0_cpp/codes'));
    }
    const hit = tbIndex.get(uuid);
    if (hit) return hit;
    // Miss: the file may have been created after the index was
    // built (e.g. in another window). Rebuild once and retry.
    if (!retried) {
      tbIndex = null;
      return resolveUuid(uuid, true);
    }
    return null;
  };

  // MPE preview: crossnote resolves unsupported schemes (vscode:,
  // command:) as relative file paths, and parser.js runs in a vm
  // sandbox without require/fs, so it cannot scan the uuid index
  // itself. Instead this extension embeds a uuid -> absolute path
  // map (only uuids actually referenced from textbook md files)
  // into ~/.local/state/crossnote/parser.js; the parser rewrites
  // @tb/@cpp links to paths relative to the referencing md file
  // (absolute paths and file:// URIs get concatenated onto the
  // workspace by crossnote). The hook gets no filePath, so the
  // parser identifies the source md by its first-line uuid and
  // looks up its directory in an embedded SRC map. Regenerated on
  // activation and after save/create/delete/rename (debounced).
  let parserGenTimer = null;
  const generateMpeParser = () => {
    try {
      const fs = require('fs');
      const refs = new Set();
      const srcDirs = {};
      const refRe = /@(?:tb|cpp):([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/g;
      const ownRe = /<!--\s*uuid:\s*([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\s*-->/;
      const walk = (dir) => {
        let entries;
        try { entries = fs.readdirSync(dir, { withFileTypes: true }); }
        catch { return; }
        for (const e of entries) {
          if (e.name.startsWith('.')) continue;
          const full = path.join(dir, e.name);
          if (e.isDirectory()) walk(full);
          else if (e.name.endsWith('.md')) {
            let text;
            try { text = fs.readFileSync(full, 'utf8'); } catch { continue; }
            let m;
            let hasRef = false;
            while ((m = refRe.exec(text)) !== null) { refs.add(m[1]); hasRef = true; }
            if (hasRef) {
              const own = text.match(ownRe);
              if (own) srcDirs[own[1]] = path.dirname(full);
            }
          }
        }
      };
      walk(path.join(os.homedir(), 'Learning/0_textbooks'));
      const map = {};
      for (const uuid of refs) {
        const hit = resolveUuid(uuid);
        if (hit) map[uuid] = hit;
      }
      const parserPath = path.join(os.homedir(),
        '.local/state/crossnote/parser.js');
      const content = `({\n` +
        `  // Generated by huafan.textbook-split: @tb/@cpp preview links.\n` +
        `  // Do not edit; regenerated on activation/save. Map: uuid -> path.\n` +
        `  onWillParseMarkdown: async function(markdown) {\n` +
        `    const MAP = ${JSON.stringify(map)};\n` +
        `    const SRC = ${JSON.stringify(srcDirs)};\n` +
        `    const own = markdown.match(/<!--\\s*uuid:\\s*([0-9a-f-]{36})\\s*-->/);\n` +
        `    const srcDir = own ? SRC[own[1]] : null;\n` +
        `    const rel = (target) => {\n` +
        `      if (!srcDir) return null;\n` +
        `      const a = srcDir.split('/').filter(Boolean);\n` +
        `      const b = target.split('/').filter(Boolean);\n` +
        `      let i = 0;\n` +
        `      while (i < a.length && i < b.length && a[i] === b[i]) i++;\n` +
        `      const parts = [];\n` +
        `      for (let k = i; k < a.length; k++) parts.push('..');\n` +
        `      for (let k = i; k < b.length; k++) parts.push(encodeURIComponent(b[k]).replace(/%2B/g, '+'));\n` +
        `      return parts.join('/') || '.';\n` +
        `    };\n` +
        `    const parts = markdown.split(/(^\`\`\`[^\\n]*\\n[\\s\\S]*?^\`\`\`[^\\n]*$)/m);\n` +
        `    return parts.map((part, i) => {\n` +
        `      if (i % 2 === 1) return part;\n` +
        `      return part.replace(\n` +
        `        /\\]\\(@(tb|cpp):([0-9a-f-]{36})(?::(\\d+))?\\)/g,\n` +
        `        (m, kind, uuid, line) => {\n` +
        `          const target = MAP[uuid];\n` +
        `          if (!target) return m;\n` +
        `          const r = rel(target);\n` +
        `          if (!r) return m;\n` +
        `          return '](' + r + (line ? '#L' + line : '') + ')';\n` +
        `        });\n` +
        `    }).join('');\n` +
        `  },\n` +
        `  onDidParseMarkdown: async function(html) { return html; },\n` +
        `})\n`;
      let prev = '';
      try { prev = fs.readFileSync(parserPath, 'utf8'); } catch {}
      if (prev !== content) {
        fs.mkdirSync(path.dirname(parserPath), { recursive: true });
        fs.writeFileSync(parserPath, content);
      }
    } catch {}
  };
  const scheduleMpeParser = () => {
    if (parserGenTimer) clearTimeout(parserGenTimer);
    parserGenTimer = setTimeout(generateMpeParser, 2000);
  };
  scheduleMpeParser();
  context.subscriptions.push(
    vscode.workspace.onDidSaveTextDocument(scheduleMpeParser),
    vscode.workspace.onDidCreateFiles(scheduleMpeParser),
    vscode.workspace.onDidDeleteFiles(scheduleMpeParser),
    vscode.workspace.onDidRenameFiles(scheduleMpeParser)
  );

  // Make ~/... paths clickable in code comments (e.g. a textbook
  // link pasted into a .cpp file): Cmd+click opens the file.
  context.subscriptions.push(
    vscode.languages.registerDocumentLinkProvider(
      [{ language: 'cpp' }, { language: 'c' }, { language: 'markdown' }],
      {
        provideDocumentLinks(document) {
          const links = [];
          // @tb:<uuid> links -> real file via uuid index
          const uuidRe = /@(?:tb|cpp):([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})(?::(\d+))?/g;
          for (let i = 0; i < document.lineCount; i++) {
            const text = document.lineAt(i).text;
            let m;
            while ((m = uuidRe.exec(text)) !== null) {
              const target = resolveUuid(m[1]);
              if (!target) continue;
              const range = new vscode.Range(i, m.index, i, m.index + m[0].length);
              const line = m[2] ? parseInt(m[2], 10) : null;
              const uri = vscode.Uri.parse(
                'command:textbookSplit.openTbLink?' +
                encodeURIComponent(JSON.stringify([m[1], line, document.uri.fsPath])));
              links.push(new vscode.DocumentLink(range, uri));
            }
          }
          const re = /~\/[^\s)\]]+\.(?:md|cpp|h|hpp|py)/g;
          for (let i = 0; i < document.lineCount; i++) {
            const text = document.lineAt(i).text;
            let m;
            while ((m = re.exec(text)) !== null) {
              const target = path.join(os.homedir(), m[0].slice(2));
              const range = new vscode.Range(i, m.index, i, m.index + m[0].length);
              const line = m[2] ? parseInt(m[2], 10) : null;
              const uri = line
                ? vscode.Uri.parse('command:textbookSplit.openTbLink?' +
                    encodeURIComponent(JSON.stringify([m[1], line])))
                : vscode.Uri.file(target);
              links.push(new vscode.DocumentLink(range, uri));
            }
          }
          return links;
        }
      })
  );

  // Editor version: copy uuid link with the cursor line number,
  // [title](@tb:<uuid>:123). Clicking opens at that line.
  context.subscriptions.push(
    vscode.commands.registerCommand('textbookSplit.copySectionLinkLine', async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      const fsPath = editor.document.uri.fsPath;
      const line = editor.selection.active.line + 1;
      const title = path.basename(fsPath, '.md');
      const uuid = fileUuid(fsPath);
      if (!uuid) {
        vscode.window.showWarningMessage('该文件还没有 uuid，先跑一次 cc');
        return;
      }
      const link = `// [${anchorLinkTitle(title)}](@tb:${uuid}:${line})`;
      await grabAnchor(path.basename(fsPath), line, title, link);
    }),
    vscode.commands.registerCommand('textbookSplit.openTbLink', async (hash, line, sourcePath) => {
      const target = resolveUuid(hash);
      if (!target) {
        vscode.window.showWarningMessage(`找不到 @tb:${hash} 对应的文件`);
        return;
      }
      // Open in the target's own project window: cpp -> upward
      // CMakeLists.txt root; textbook md -> upward book root
      // (00_大纲.md); 记忆本 keeps its own root. Plain
      // `code <root> --goto <file>:<line>` (no -n/-r): VS Code
      // focuses the window already showing that folder, else
      // opens a new window with it. -r would reuse the last
      // active window and replace the textbook window.
      const fs = require('fs');
      const findRootUpward = (file, markers) => {
        let dir = path.dirname(file);
        while (true) {
          if (markers.some((m) => fs.existsSync(path.join(dir, m))))
            return dir;
          const parent = path.dirname(dir);
          if (parent === dir) return null;
          dir = parent;
        }
      };
      const recRoot = path.join(os.homedir(),
        'Learning/0_textbooks/0tg_recitation/0t_recitation');
      // Project root of any file: cpp -> nearest CMakeLists.txt
      // upward; textbook md -> nearest book outline upward;
      // 记忆本 keeps its own root.
      const rootFor = (file) => !file ? null
        : file.startsWith(recRoot + path.sep)
          ? recRoot
          : file.endsWith('.cpp') || file.endsWith('.h') ||
              file.endsWith('.hpp') || file.endsWith('.c')
            ? findRootUpward(file, ['CMakeLists.txt'])
            : findRootUpward(file,
                ['00_大纲.md', '0_大纲.md', '0_CONTENTS.md']);
      const root = rootFor(target);
      // Same project/book as the file containing the link: stay
      // in this window. Different project/book (cpp -> textbook,
      // textbook -> cpp, other cpp project, other book): go to
      // the window showing that root, or a new one. Comparing
      // source vs target roots (not workspace folders) also
      // works when this window's folder is a parent/subdir of
      // the project, or a multi-root window holding both.
      const src = sourcePath ||
        (vscode.window.activeTextEditor &&
          vscode.window.activeTextEditor.document.uri.fsPath);
      const sourceRoot = rootFor(src);
      const wsRoots = (vscode.workspace.workspaceFolders || [])
        .map((f) => f.uri.fsPath);
      // Stay only if source and target share a root AND this
      // window actually shows that project (folder is the root,
      // inside it, or a parent of it). A cpp tab sitting in a
      // textbook window still jumps to the cpp project window.
      const windowShowsRoot = root && wsRoots.some((w) =>
        w === root || root.startsWith(w + path.sep) ||
        w.startsWith(root + path.sep));
      const sameProject = root && (sourceRoot
        ? sourceRoot === root && windowShowsRoot
        : wsRoots.includes(root));
      if (root && !sameProject) {
        const { execFile } = require('child_process');
        const goto = line ? `${target}:${line}` : target;
        const args = [root, '--goto', goto];
        execFile('code', args, (err) => {
          if (err) {
            const cli = path.join(path.dirname(process.execPath),
              '../Resources/app/bin/code');
            execFile(cli, args, (err2) => {
              if (err2) vscode.window.showErrorMessage(
                `打开项目窗口失败: ${err2.message}`);
            });
          }
        });
        return;
      }
      const doc = await vscode.workspace.openTextDocument(target);
      const editor = await vscode.window.showTextDocument(doc);
      if (line) {
        const pos = new vscode.Position(Math.max(0, line - 1), 0);
        editor.selection = new vscode.Selection(pos, pos);
        editor.revealRange(new vscode.Range(pos, pos),
          vscode.TextEditorRevealType.InCenter);
      }
    })
  );

  // 代码块避让: if splice index `at` (insert before lines[at])
  // falls inside a fenced code block, move it to just after the
  // closing fence so links render in preview. Unclosed fence:
  // insert at end of file.
  const fenceSafeIndex = (lines, at) => {
    const isFence = (l) => /^\s*(```|~~~)/.test(l);
    let inFence = false;
    for (let i = 0; i < at && i < lines.length; i++) {
      if (isFence(lines[i])) inFence = !inFence;
    }
    if (!inFence) return at;
    for (let i = at; i < lines.length; i++) {
      if (isFence(lines[i])) return i + 1;
    }
    return lines.length;
  };

  // 回链插入对方文件: go through the editor buffer
  // (WorkspaceEdit), NOT fs.writeFileSync. Writing disk directly
  // while the target is open unsaved in another window leaves
  // that window showing stale content, and saving it overwrites
  // the backlink. Returns {at} 0-based index, {duplicate:true},
  // plus openHere so caller can warn about other windows.
  const insertBacklink = async (file, backLink, dupNeedle, wantAt, fenceSafe) => {
    const openHere = vscode.workspace.textDocuments.some(
      (d) => d.uri.fsPath === file);
    const doc = await vscode.workspace.openTextDocument(file);
    const wasDirty = doc.isDirty;
    const lines = doc.getText().split('\n');
    if (lines.some((l) => l.includes(dupNeedle))) {
      return { duplicate: true, openHere };
    }
    let at = wantAt == null ? lines.length
      : Math.min(wantAt, lines.length);
    if (fenceSafe) at = fenceSafeIndex(lines, at);
    // 教材 md 里链接行前后留空行 (已有空行不重复加); cpp 不加.
    const blankPad = file.endsWith('.md');
    const edit = new vscode.WorkspaceEdit();
    if (at >= doc.lineCount) {
      const last = doc.lineAt(doc.lineCount - 1);
      if (!blankPad) {
        edit.insert(doc.uri, last.range.end,
          (last.text.trim() ? '\n' : '') + backLink + '\n');
      } else if (last.text.trim()) {
        edit.insert(doc.uri, last.range.end, '\n\n' + backLink + '\n');
        at = doc.lineCount + 1;
      } else if (doc.lineCount > 1 &&
          doc.lineAt(doc.lineCount - 2).text.trim()) {
        edit.insert(doc.uri, last.range.end, '\n' + backLink + '\n');
        at = doc.lineCount;
      } else {
        edit.insert(doc.uri, last.range.end, backLink + '\n');
        at = doc.lineCount - 1;
      }
    } else if (blankPad) {
      const needBefore = at > 0 && lines[at - 1].trim() !== '';
      const needAfter = lines[at].trim() !== '';
      edit.insert(doc.uri, new vscode.Position(at, 0),
        (needBefore ? '\n' : '') + backLink + '\n' +
        (needAfter ? '\n' : ''));
      if (needBefore) at += 1;
    } else {
      edit.insert(doc.uri, new vscode.Position(at, 0), backLink + '\n');
    }
    await vscode.workspace.applyEdit(edit);
    // Clean before: save so disk matches. Dirty before: leave
    // dirty in the buffer, visible to the user, not overwritten.
    if (!wasDirty) await doc.save();
    return { at, openHere, wasDirty };
  };
  const backlinkNote = (r) => r.openHere ? ''
    : '。若该文件在另一窗口打开且未保存，先在那个窗口 Revert File 重新载入，不要直接保存旧内容';

  // 粘贴时新起一行: insert text on its own line. Empty cursor
  // line: insert there. Line with content: insert on the next
  // line. In markdown, cursor inside a fenced code block moves
  // insertion to after the closing fence. Returns the 1-based
  // line number the text landed on.
  const insertOnOwnLine = async (editor, text) => {
    const doc = editor.document;
    let line = editor.selection.active.line;
    if (doc.uri.fsPath.endsWith('.md')) {
      const lines = doc.getText().split('\n');
      // Empty cursor line: link goes on it. Content line: link
      // goes on the next line. Inside a fence: after the closing
      // fence. Link line gets a blank line before and after
      // (not duplicated where one already exists).
      const desiredAt = doc.lineAt(line).text.trim() ? line + 1 : line;
      const at = fenceSafeIndex(lines, desiredAt);
      if (at >= doc.lineCount) {
        const last = doc.lineAt(doc.lineCount - 1);
        if (last.text.trim()) {
          await editor.edit((eb) =>
            eb.insert(last.range.end, '\n\n' + text + '\n'));
          return doc.lineCount + 2;
        }
        if (doc.lineCount > 1 &&
            doc.lineAt(doc.lineCount - 2).text.trim()) {
          await editor.edit((eb) =>
            eb.insert(last.range.end, '\n' + text + '\n'));
          return doc.lineCount + 1;
        }
        await editor.edit((eb) => eb.insert(last.range.end, text + '\n'));
        return doc.lineCount;
      }
      const needBefore = at > 0 && lines[at - 1].trim() !== '';
      const needAfter = lines[at].trim() !== '';
      await editor.edit((eb) => eb.insert(new vscode.Position(at, 0),
        (needBefore ? '\n' : '') + text + '\n' +
        (needAfter ? '\n' : '')));
      return at + (needBefore ? 1 : 0) + 1;
    }
    const lineText = doc.lineAt(line).text;
    if (!lineText.trim()) {
      await editor.edit((eb) =>
        eb.insert(new vscode.Position(line, 0), text));
      return line + 1;
    }
    const end = new vscode.Position(line, lineText.length);
    await editor.edit((eb) => eb.insert(end, '\n' + text));
    return line + 2;
  };

  // 拷贝教材链接 (in a .cpp editor): insert the textbook link from
  // the clipboard at the cursor, and write this cpp file's link
  // back into the textbook at the linked line (bidirectional).
  const insertTbAnchor = async (editor, clip, backlink = true) => {
      const m = clip.match(/@tb:([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})(?::(\d+))?/);
      if (!m) {
        vscode.window.showWarningMessage(
          '锚点文件和剪贴板里都没有教材锚点，先在教材里右键「抓取锚点」');
        return;
      }
      const hash = m[1];
      const tbLine = m[2] ? parseInt(m[2], 10) : null;
      const tbFile = resolveUuid(hash);
      if (!tbFile) {
        vscode.window.showWarningMessage(`找不到 @tb:${hash} 对应的教材文件`);
        return;
      }
      clip = normalizeAnchorLink(clip).trim();
      const insertText = clip.startsWith('//') ? clip : '// ' + clip;
      const insertedLine = await insertOnOwnLine(editor, insertText);
      if (!backlink) return; // 粘贴锚点: insert only, no backlink
      // Write the cpp link back into the textbook.
      const cppPath = editor.document.uri.fsPath;
      const cppHash = fileUuid(cppPath);
      if (!cppHash) {
        vscode.window.showWarningMessage('本文件还没有 uuid，先跑一次 scp');
        return;
      }
      const cppTitle = path.basename(cppPath, '.cpp');
      const backLink = `> 代码：[${anchorLinkTitle(cppTitle)}](@cpp:${cppHash}:${insertedLine})`;
      const r = await insertBacklink(tbFile, backLink,
        `@cpp:${cppHash}`, tbLine, true);
      if (r.duplicate) {
        vscode.window.showInformationMessage('教材里已有本文件的链接，未重复插入');
        return;
      }
      vscode.window.showInformationMessage(
        `已双向链接：教材第 ${r.at + 1} 行插入 ${backLink}${backlinkNote(r)}`);
  };
  context.subscriptions.push(
    vscode.commands.registerCommand('textbookSplit.insertTextbookLink', async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      await insertTbAnchor(editor, await latestAnchorLink('tb'), true);
    }),
    // 粘贴锚点 (cpp editor): insert newest textbook anchor only.
    vscode.commands.registerCommand('textbookSplit.insertTextbookLinkOnly', async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      await insertTbAnchor(editor, await latestAnchorLink('tb'), false);
    })
  );

  const insertCppAnchor = async (editor, clip, backlink = true) => {
      const m = clip.match(/@cpp:([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})(?::(\d+))?/);
      if (!m) {
        vscode.window.showWarningMessage(
          '锚点文件和剪贴板里都没有 cpp 锚点，先在 cpp 里右键「抓取锚点」');
        return;
      }
      const cppFile = resolveUuid(m[1]);
      if (!cppFile) {
        vscode.window.showWarningMessage(`找不到 @cpp:${m[1]} 对应的文件`);
        return;
      }
      const cppLine = m[2] ? parseInt(m[2], 10) : null;
      const insertText = '> 代码：' + normalizeAnchorLink(clip).trim().replace(/^\/\/\s*/, '');
      const insertedLine = await insertOnOwnLine(editor, insertText);
      if (!backlink) return; // 粘贴锚点: insert only, no backlink
      const tbPath = editor.document.uri.fsPath;
      const tbHash = fileUuid(tbPath);
      if (!tbHash) {
        vscode.window.showWarningMessage('本节还没有 uuid，先跑一次 cc');
        return;
      }
      const tbTitle = path.basename(tbPath, '.md');
      const backLink = `// [${anchorLinkTitle(tbTitle)}](@tb:${tbHash}:${insertedLine})`;
      const r = await insertBacklink(cppFile, backLink,
        `@tb:${tbHash}`, cppLine, false);
      if (r.duplicate) {
        vscode.window.showInformationMessage('cpp 里已有本节的链接，未重复插入');
        return;
      }
      vscode.window.showInformationMessage(
        `已双向链接：cpp 第 ${r.at + 1} 行插入 ${backLink}${backlinkNote(r)}`);
  };

  // Symmetric pair in the cpp editor: copy this file's link.
  context.subscriptions.push(
    vscode.commands.registerCommand('textbookSplit.copyCppLink', async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      const fsPath = editor.document.uri.fsPath;
      const line = editor.selection.active.line + 1;
      const title = path.basename(fsPath, '.cpp');
      const uuid = fileUuid(fsPath);
      if (!uuid) {
        vscode.window.showWarningMessage('该文件还没有 uuid，先跑一次 scp');
        return;
      }
      const link = `// [${anchorLinkTitle(title)}](@cpp:${uuid}:${line})`;
      await grabAnchor(path.basename(fsPath), line, title, link);
    }),
    // In the textbook editor: paste the newest cpp anchor.
    vscode.commands.registerCommand('textbookSplit.insertCppLink', async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      await insertCppAnchor(editor, await latestAnchorLink('cpp'), true);
    }),
    // 粘贴锚点 (textbook editor): insert newest cpp anchor only.
    vscode.commands.registerCommand('textbookSplit.insertCppLinkOnly', async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      await insertCppAnchor(editor, await latestAnchorLink('cpp'), false);
    }),
    // 选择锚点: pick one of the saved anchors (newest first).
    vscode.commands.registerCommand('textbookSplit.pickAnchor', async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      const isCpp = editor.document.languageId === 'cpp';
      const kind = isCpp ? 'tb' : 'cpp';
      const anchors = readAnchors().filter((a) => a.link.includes(`@${kind}:`));
      if (!anchors.length) {
        vscode.window.showWarningMessage(
          `锚点文件里还没有${isCpp ? '教材' : 'cpp'}锚点，先右键「抓取锚点」`);
        return;
      }
      const picked = await vscode.window.showQuickPick(
        anchors.map((a) => ({
          label: `${anchorDisplayName(a.title || a.file)}${a.line ? ':' + a.line : ''}`,
          anchor: a,
        })),
        { placeHolder: '选择要插入的锚点（最新在最上面）' });
      if (!picked) return;
      if (isCpp) await insertTbAnchor(editor, picked.anchor.link);
      else await insertCppAnchor(editor, picked.anchor.link);
    })
  );

  return {
    extendMarkdownIt(md) {
      const defaultRender = md.renderer.rules.link_open ||
        ((tokens, idx, options, env, self) =>
          self.renderToken(tokens, idx, options));
      md.renderer.rules.link_open = (tokens, idx, options, env, self) => {
        const token = tokens[idx];
        const hrefIdx = token.attrIndex('href');
        if (hrefIdx >= 0) {
          const href = token.attrs[hrefIdx][1];
          const m = href.match(/^@(?:tb|cpp):([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})(?::(\d+))?$/);
          if (m) {
            const line = m[2] ? parseInt(m[2], 10) : null;
            token.attrs[hrefIdx][1] =
              'command:textbookSplit.openTbLink?' +
              encodeURIComponent(JSON.stringify([m[1], line]));
          }
        }
        return defaultRender(tokens, idx, options, env, self);
      };
      return md;
    },
  };
}

function deactivate() {}

module.exports = { activate, deactivate };
