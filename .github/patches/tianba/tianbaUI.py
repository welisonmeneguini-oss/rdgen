#!/usr/bin/env python3
"""TianBa Suporte: visual da tela inicial do programa.

Roda no checkout do RustDesk, antes do build do Flutter:
  - coloca o mascote da TianBa (flutter/assets/tianba_mascote.png) logo abaixo
    da senha, com uma frase curta de confiança;
  - logo abaixo da senha, a escolha "Muda a cada acesso" / "Senha fixa"
    (a senha fixa usa a janela padrão do RustDesk, com as regras de senha forte;
    voltar para "Muda a cada acesso" apaga a senha fixa).

Se a TianBa não estiver no ambiente (TIANBA_UI != '1') não faz nada.
Se o código do RustDesk mudar e um ponto não for encontrado, avisa e segue:
o programa sai sem o enfeite, mas nunca quebra o build.

Uso: python tianbaUI.py <caminho-do-mascote.png>
"""

import os
import shutil
import sys

DART = os.path.join("flutter", "lib", "desktop", "pages", "desktop_home_page.dart")
ASSET = os.path.join("flutter", "assets", "tianba_mascote.png")

ANCHOR = "      if (!isOutgoingOnly) buildPasswordBoard(context),\n"

MASCOT = """      if (!isOutgoingOnly)
        Padding(
          padding: const EdgeInsets.only(left: 16, right: 16, top: 14, bottom: 8),
          child: Column(
            children: [
              Image.asset('assets/tianba_mascote.png',
                  height: 120,
                  fit: BoxFit.contain,
                  filterQuality: FilterQuality.medium,
                  errorBuilder: (ctx, e, s) => const SizedBox.shrink()),
              const SizedBox(height: 8),
              Text(
                Platform.localeName.startsWith('pt')
                    ? 'Passe o ID e a senha só para o técnico da TianBa.'
                    : Platform.localeName.startsWith('es')
                        ? 'Comparta el ID y la contraseña solo con el técnico de TianBa.'
                        : Platform.localeName.startsWith('zh')
                            ? '只把 ID 和密码告诉 TianBa 技术员。'
                            : 'Share the ID and password only with the TianBa technician.',
                textAlign: TextAlign.center,
                style: TextStyle(
                    fontSize: 11,
                    height: 1.3,
                    color: Theme.of(context)
                        .textTheme
                        .bodySmall
                        ?.color
                        ?.withOpacity(0.75)),
              ),
            ],
          ),
        ),
"""


TOGGLE = """      if (!isOutgoingOnly)
        Consumer<ServerModel>(builder: (context, model, child) {
          final fixed = model.verificationMethod == kUsePermanentPassword;
          final lc = Platform.localeName;
          String t3(String pt, String en, String es) =>
              lc.startsWith('pt') ? pt : (lc.startsWith('es') ? es : en);
          Widget opt(bool sel, String label, IconData ic, VoidCallback onTap) =>
              Expanded(
                child: InkWell(
                  borderRadius: BorderRadius.circular(8),
                  onTap: sel ? null : onTap,
                  child: Container(
                    padding:
                        const EdgeInsets.symmetric(vertical: 7, horizontal: 4),
                    decoration: BoxDecoration(
                      color: sel ? MyTheme.accent : Colors.transparent,
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Column(children: [
                      Icon(ic,
                          size: 16,
                          color: sel ? Colors.white : MyTheme.accent),
                      const SizedBox(height: 2),
                      Text(label,
                          textAlign: TextAlign.center,
                          style: TextStyle(
                              fontSize: 11,
                              fontWeight: FontWeight.w600,
                              color: sel ? Colors.white : MyTheme.accent)),
                    ]),
                  ),
                ),
              );
          return Container(
            margin: const EdgeInsets.only(left: 16, right: 16, top: 2, bottom: 4),
            padding: const EdgeInsets.all(3),
            decoration: BoxDecoration(
              border: Border.all(color: MyTheme.accent.withOpacity(0.35)),
              borderRadius: BorderRadius.circular(10),
            ),
            child: Row(children: [
              opt(
                  !fixed,
                  t3('Muda a cada acesso', 'Changes every session',
                      'Cambia en cada acceso'),
                  Icons.autorenew, () async {
                await bind.mainSetPermanentPasswordWithResult(password: '');
                await model.setVerificationMethod(kUseTemporaryPassword);
                await bind.mainUpdateTemporaryPassword();
              }),
              const SizedBox(width: 3),
              opt(fixed, t3('Senha fixa', 'Fixed password', 'Contraseña fija'),
                  Icons.lock_outline, () {
                setPasswordDialog(notEmptyCallback: () async {
                  await model.setVerificationMethod(kUsePermanentPassword);
                });
              }),
            ]),
          );
        }),
"""


def warn(msg):
    print("::warning::TianBa UI: " + msg)


def main():
    if os.environ.get("TIANBA_UI", "1") != "1":
        print("TianBa UI: desligado")
        return 0
    src = sys.argv[1] if len(sys.argv) > 1 else "tianba_mascote.png"
    if not os.path.isfile(src):
        warn("mascote não encontrado: " + src)
        return 0
    if not os.path.isfile(DART):
        warn("arquivo não encontrado: " + DART)
        return 0

    with open(DART, encoding="utf-8") as f:
        code = f.read()
    if "tianba_mascote.png" in code:
        print("TianBa UI: já aplicado")
        return 0
    if code.count(ANCHOR) != 1:
        warn("ponto da senha não encontrado; segue sem o mascote")
        return 0

    shutil.copyfile(src, ASSET)
    code = code.replace(ANCHOR, ANCHOR + TOGGLE + MASCOT, 1)
    with open(DART, "w", encoding="utf-8") as f:
        f.write(code)
    print("TianBa UI: mascote abaixo da senha aplicado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
