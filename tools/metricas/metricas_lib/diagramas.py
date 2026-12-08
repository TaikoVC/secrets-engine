"""`metricas diagramas`: genera los dos diagramas del reporte que no son
gráficas de una métrica:

  - flujo_calculo_ia.png  -> Figura 2: cómo calcula la herramienta (datos del
    historial tomados de metricas_resultados/defectos/defectos.json).
  - componentes.png       -> Figura 3: arquitectura de componentes de
    secrets-engine, dibujada a partir de lo que está en el código:
      * client/client.go      Authorize, GetSecrets, Version, ListPlugins
      * plugin/setup.go       el plugin expone PluginService y, detrás del
                              interceptor de registro (plugin/lifecycle.go),
                              ResolverService o AccessControlService
      * plugin/register.go    el plugin se registra con RegisterService
      * plugins/pass          guarda en store/keychain
      * plugins/credentialhelper usa docker-credential-helpers
      * x/api/*/v1            contratos protobuf y rutas del socket
    El demonio que implementa los servicios NO está en este repositorio
    (se distribuye con Docker Desktop y los paquetes de Docker CE).
"""
import os

from . import comun, defectos

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

AZ, VERDE, GRIS, NAR, MOR = "#2a78d6", "#0ca30c", "#898781", "#eb6834", "#7c3aed"
T1, T2, SUP = "#0b0b0b", "#52514e", "#fcfcfb"


def _caja(ax, x, y, w, h, titulo, lineas=(), borde=AZ, fondo="white", tam=8.6, punteada=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", lw=1.5,
                                ec=borde, fc=fondo, ls="--" if punteada else "-", zorder=2))
    ax.text(x + w / 2, y + h - 0.12, titulo, ha="center", va="top", fontsize=tam + 0.9, fontweight="bold", zorder=3)
    for i, l in enumerate(lineas):
        ax.text(x + w / 2, y + h - 0.45 - i * 0.24, l, ha="center", va="top", fontsize=tam, color=T2, zorder=3)


def _flecha(ax, x0, y0, x1, y1, texto=None, color=T2, doble=False, dx=0.0, dy=0.0):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), zorder=1,
                arrowprops=dict(arrowstyle="<|-|>" if doble else "-|>", color=color, lw=1.3))
    if texto:
        ax.text((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, texto, ha="center", va="center", fontsize=7.6, color=T2,
                bbox=dict(boxstyle="round,pad=0.15", fc=SUP, ec="none"), zorder=4)


def flujo(ruta, dat):
    fig, ax = plt.subplots(figsize=(10, 4.3))
    fig.patch.set_facecolor(SUP)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.3)
    ax.axis("off")
    cajas = [
        (1.15, "1. Datos reales", ["código fuente (6 módulos)", "pruebas *_test.go",
                                   f"historial git: {dat['total_commits_no_merge']} commits,",
                                   f"{dat['n_merges']} PR, {dat['n_tags_release']} releases"]),
        (3.6, "2. Herramientas base", ["gocyclo", "go test -coverprofile", "cloc", "git log / diff / blame",
                                       "go.work, go.mod, imports"]),
        (6.15, "3. CLI metricas (Python)", ["aplica la fórmula", "minería de defectos (SZZ)", "valora vs. referencias",
                                            "redacta interpretación", "con las cifras reales"]),
        (8.75, "4. Salidas", ["terminal: tablas y", "RESULTADO GENERAL", "JSON y Markdown", "gráficas PNG",
                              "resumen y esquemas"]),
    ]
    for x, t, ls in cajas:
        ax.add_patch(FancyBboxPatch((x - 1.05, 1.75), 2.1, 2.05, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    lw=1.5, ec=AZ, fc="white"))
        ax.text(x, 3.62, t, ha="center", va="top", fontsize=9.5, fontweight="bold")
        for i, l in enumerate(ls):
            ax.text(x, 3.25 - i * 0.27, l, ha="center", va="top", fontsize=8.3, color=T2)
    for x0, x1 in ((2.2, 2.55), (4.65, 5.1), (7.2, 7.7)):
        ax.annotate("", xy=(x1, 2.78), xytext=(x0, 2.78), arrowprops=dict(arrowstyle="-|>", color=T2, lw=1.4))
    ax.add_patch(FancyBboxPatch((3.3, 0.2), 5.55, 1.05, boxstyle="round,pad=0.02,rounding_size=0.06",
                                lw=1.5, ec=VERDE, fc="white"))
    ax.text(6.07, 1.1, "Claude Code en la terminal (opcional)", ha="center", va="top", fontsize=9.5, fontweight="bold")
    ax.text(6.07, 0.78, "pedido en lenguaje natural o /metricas  →  ejecuta la CLI  →  lee JSON/MD  →  explica",
            ha="center", va="top", fontsize=8.3, color=T2)
    ax.text(6.07, 0.48, "(nunca estima cifras: siempre usa la herramienta)", ha="center", va="top", fontsize=8, color=T2)
    ax.annotate("", xy=(6.15, 1.75), xytext=(6.15, 1.27), arrowprops=dict(arrowstyle="<|-|>", color=VERDE, lw=1.3))
    ax.add_patch(FancyBboxPatch((0.1, 0.2), 2.95, 1.05, boxstyle="round,pad=0.02,rounding_size=0.06",
                                lw=1.2, ec=GRIS, fc="#f3f3f1", ls="--"))
    ax.text(1.57, 1.1, "IA en el desarrollo (Claude)", ha="center", va="top", fontsize=9.5, fontweight="bold")
    ax.text(1.57, 0.78, "diseñó el método, escribió y", ha="center", va="top", fontsize=8.3, color=T2)
    ax.text(1.57, 0.53, "validó el código de la CLI", ha="center", va="top", fontsize=8.3, color=T2)
    ax.text(0.1, 4.2, "Cómo se calculan las métricas", fontsize=11.5, fontweight="bold", va="top")
    fig.tight_layout()
    fig.savefig(ruta, dpi=170, facecolor=SUP)
    plt.close(fig)
    return ruta


def componentes(ruta):
    fig, ax = plt.subplots(figsize=(10.7, 7.1))
    fig.patch.set_facecolor(SUP)
    ax.set_xlim(0, 10.7)
    ax.set_ylim(0, 7.1)
    ax.axis("off")
    ax.text(0.15, 6.95, "Arquitectura de componentes de secrets-engine", fontsize=12.5, fontweight="bold", va="top")
    ax.text(0.15, 6.62, "Recuadros azules = módulos de este repositorio · punteado = fuera del repositorio",
            fontsize=8.6, color=T2, va="top")

    # fila 1: consumidor -> client
    _caja(ax, 0.2, 5.2, 2.6, 1.05, "Consumidor", ["Docker CLI / Compose", "(referencias se://)"], borde=GRIS,
          fondo="#f3f3f1", punteada=True)
    _caja(ax, 3.4, 5.2, 3.0, 1.05, "client", ["GetSecrets · Authorize · Version", "ListPlugins · Enable/Disable"])
    _flecha(ax, 2.8, 5.72, 3.4, 5.72)
    # demonio (fuera del repo)
    _caja(ax, 7.0, 4.65, 3.5, 1.6, "Demonio Secrets Engine",
          ["(no está en este repositorio:", "se distribuye con Docker Desktop)", "implementa los contratos de x/api",
           "socket local daemon.sock"], borde=GRIS, fondo="#f3f3f1", punteada=True)
    _flecha(ax, 6.4, 5.72, 7.0, 5.72, "RPC", dy=0.18)

    # fila 2: x (contratos) ancho
    _caja(ax, 0.2, 3.35, 10.3, 0.95, "x  (API compartida)",
          ["contratos protobuf/Connect · resolver: ResolverService, AuthorizerService · plugins: RegisterService,",
           "PluginService, PluginManagementService · health: VersionService · accesscontrol · ipc · secrets"],
          tam=8.2)
    _flecha(ax, 4.9, 5.2, 4.9, 4.3, "usa")
    _flecha(ax, 8.75, 4.65, 8.75, 4.3, "implementa", color=GRIS)

    # fila 3: plugin SDK
    _caja(ax, 2.3, 1.75, 6.1, 1.15, "plugin  (SDK para escribir plugins)",
          ["se registra con RegisterService · expone PluginService y, detrás del", "interceptor de registro "
           "(lifecycle.go), ResolverService o AccessControlService"], tam=8.2)
    _flecha(ax, 5.35, 2.9, 5.35, 3.35, "usa")

    # fila 4: plugins y backends
    _caja(ax, 0.2, 0.15, 3.1, 1.15, "plugins/credentialhelper", ["adapta docker-credential-*", "(docker-credential-helpers)"])
    _caja(ax, 3.55, 0.15, 2.9, 1.15, "plugins/pass", ["docker pass: guarda los", "secretos en store/keychain"])
    _caja(ax, 6.85, 0.15, 3.65, 1.15, "store  (backends)",
          ["keychain: GNOME Keyring/KWallet (D-Bus),", "Keychain de macOS, Credential Manager;", "posixage: archivos cifrados con age"],
          tam=8.0)
    _flecha(ax, 1.75, 1.3, 2.9, 1.75, "usa SDK", dx=-0.35)
    _flecha(ax, 5.0, 1.3, 5.0, 1.75, "usa SDK", dx=0.45)
    _flecha(ax, 6.45, 0.72, 6.85, 0.72)
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.99)
    fig.savefig(ruta, dpi=170, facecolor=SUP)
    plt.close(fig)
    return ruta


def diagramas(args=None):
    dat = defectos.minar()
    d = comun.carpeta("reporte")
    f1 = flujo(os.path.join(d, "flujo_calculo_ia.png"), dat)
    f2 = componentes(os.path.join(d, "componentes.png"))
    print()
    print(comun.c("  Diagramas del reporte (Figuras 2 y 3)", "neg"))
    comun.pie_archivos([f1, f2])
    return True
