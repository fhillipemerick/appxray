"""Triagem local de tecnologias. Retorna apenas rótulos conhecidos e contagens."""
import json
import os
from pathlib import Path
import stat

MAX_ENTRADAS = 25000
MAX_PASTAS = 1000
MAX_PROFUNDIDADE = 10
MAX_PACOTES = 64
MAX_BYTES = 256 * 1024

_IGNORAR = set("""
.git .svn .hg .idea .vscode .ssh .aws .azure .gnupg .kube .env secrets
node_modules bower_components vendor .venv venv .tox .nox site-packages __pycache__
.pytest_cache .mypy_cache .ruff_cache .gradle .dart_tool pods deriveddata .build
.next .nuxt .output .svelte-kit .angular .turbo .vercel .netlify .yarn .pnpm-store
.cache .parcel-cache .terraform dist build target obj out coverage htmlcov
playwright-report test-results generated
""".split())

# Um manifesto pode admitir mais de um gerenciador. Não deduzir npm de package.json.
_MANIFESTOS = {
    "package.json": ("JavaScript", ""), "deno.json": ("Deno", ""),
    "deno.jsonc": ("Deno", ""), "pyproject.toml": ("Python", ""),
    "requirements.txt": ("Python", "pip"), "Pipfile": ("Python", "Pipenv"),
    "setup.py": ("Python", ""), "pom.xml": ("JVM", "Maven"),
    "build.gradle": ("JVM", "Gradle"), "build.gradle.kts": ("JVM", "Gradle"),
    "composer.json": ("PHP", "Composer"), "go.mod": ("Go", "Go Modules"),
    "Cargo.toml": ("Rust", "Cargo"), "Gemfile": ("Ruby", "Bundler"),
    "pubspec.yaml": ("Dart", "Pub"), "Podfile": ("iOS", "CocoaPods"),
    "Package.swift": ("Swift", "Swift Package Manager"),
    "AndroidManifest.xml": ("Android", ""), "*.csproj": (".NET", "NuGet"),
}
_LOCKS = {
    "package-lock.json": "npm", "npm-shrinkwrap.json": "npm", "yarn.lock": "Yarn",
    "pnpm-lock.yaml": "pnpm", "bun.lock": "Bun", "bun.lockb": "Bun",
    "deno.lock": "Deno", "poetry.lock": "Poetry", "uv.lock": "uv",
    "Pipfile.lock": "Pipenv", "pdm.lock": "PDM", "composer.lock": "Composer",
    "Cargo.lock": "Cargo", "Gemfile.lock": "Bundler", "pubspec.lock": "Pub",
    "Podfile.lock": "CocoaPods", "Package.resolved": "Swift Package Manager",
    "gradle.lockfile": "Gradle", "packages.lock.json": "NuGet",
}
_LINGUAGENS = {
    "html": "HTML", "htm": "HTML", "css": "CSS", "scss": "Sass",
    "js": "JavaScript", "mjs": "JavaScript", "cjs": "JavaScript", "jsx": "JavaScript",
    "ts": "TypeScript", "tsx": "TypeScript", "vue": "Vue", "svelte": "Svelte",
    "astro": "Astro", "py": "Python", "php": "PHP", "go": "Go", "java": "Java",
    "kt": "Kotlin", "swift": "Swift", "dart": "Dart", "rb": "Ruby",
    "rs": "Rust", "cs": "C#", "sql": "SQL",
}
_CONFIG = {
    "tsconfig.json": "TypeScript", "angular.json": "Angular", "Dockerfile": "Docker",
    "compose.yaml": "Docker Compose", "docker-compose.yml": "Docker Compose",
    "artisan": "Laravel", "manage.py": "Django", "go.sum": "Go",
    "flutter_launcher_icons.yaml": "Flutter", "flutter_native_splash.yaml": "Flutter",
}
_FRAMEWORKS = {
    "next": "Next.js", "nuxt": "Nuxt", "vite": "Vite", "astro": "Astro",
    "svelte": "Svelte", "remix": "Remix", "tailwind": "Tailwind CSS",
    "capacitor": "Capacitor",
}
_PACOTES = {
    **_FRAMEWORKS, "react": "React", "vue": "Vue", "typescript": "TypeScript",
    "@angular/core": "Angular", "@sveltejs/kit": "SvelteKit", "tailwindcss": "Tailwind CSS",
    "@supabase/supabase-js": "Supabase", "@supabase/ssr": "Supabase",
    "firebase": "Firebase", "express": "Express", "@nestjs/core": "NestJS",
    "fastify": "Fastify", "prisma": "Prisma", "react-native": "React Native",
    "expo": "Expo", "@capacitor/core": "Capacitor", "electron": "Electron",
    "vite-plugin-pwa": "Vite PWA", "next-pwa": "Next PWA", "workbox-window": "Workbox",
    "jest": "Jest", "vitest": "Vitest", "cypress": "Cypress", "@playwright/test": "Playwright",
}
_NATIVO = {"Android", "iOS", "Flutter", "React Native", "Expo", "Capacitor", "Electron"}
_CI = {
    ".gitlab-ci.yml": "GitLab CI", "Jenkinsfile": "Jenkins",
    "bitbucket-pipelines.yml": "Bitbucket Pipelines", "azure-pipelines.yml": "Azure Pipelines",
    ".travis.yml": "Travis CI",
}


def _vinculo(info):
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _pasta_local(raiz):
    if not isinstance(raiz, (str, Path)) or not str(raiz).strip():
        raise ValueError("Indique uma pasta local para o inventário.")
    caminho = Path(raiz)
    if str(raiz).startswith(("//", "\\\\")) or caminho.drive.startswith("\\\\"):
        raise ValueError("O inventário exige uma cópia local do projeto.")
    if os.name == "nt" and caminho.drive and not caminho.root:
        raise ValueError("Informe a pasta com a unidade e o caminho completos.")
    if not caminho.is_absolute():
        caminho = Path.cwd() / caminho
    if os.name == "nt":
        import ctypes
        if ctypes.windll.kernel32.GetDriveTypeW(caminho.anchor) not in (2, 3, 5, 6):
            raise ValueError("Use uma unidade local para o inventário.")
    try:
        # Verificar do início ao fim, sem resolver um elo intermediário.
        for pasta in (*reversed(caminho.parents), caminho):
            info = pasta.lstat()
            if _vinculo(info) or not stat.S_ISDIR(info.st_mode):
                raise ValueError
        return caminho, info.st_dev
    except (OSError, ValueError):
        raise ValueError("Use uma pasta local existente, acessível e sem links ou junções.") from None


def _pacote(arquivo, sinais):
    # Apenas package.json. Ler no máximo o teto mais um byte, mesmo se o arquivo crescer.
    antes = arquivo.lstat()
    if (_vinculo(antes) or not stat.S_ISREG(antes.st_mode) or antes.st_nlink != 1
            or antes.st_size > MAX_BYTES):
        return False
    flags = getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with open(arquivo, "rb", opener=lambda p, f: os.open(p, f | flags)) as fluxo:
        if not os.path.samestat(antes, os.fstat(fluxo.fileno())):
            return False
        dados = fluxo.read(MAX_BYTES + 1)
    if len(dados) > MAX_BYTES:
        return False
    pacote = json.loads(dados.decode("utf-8-sig"))
    if not isinstance(pacote, dict):
        return False
    gerenciador = pacote.get("packageManager")
    if isinstance(gerenciador, str):
        nome = gerenciador.partition("@")[0]
        rotulos = {"npm": "npm", "pnpm": "pnpm", "yarn": "Yarn", "bun": "Bun"}
        if nome in rotulos:
            sinais["gerenciadores"].add(rotulos[nome])
    for campo in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
        deps = pacote.get(campo)
        if isinstance(deps, dict):
            sinais["tecnologias"].update(_PACOTES[k] for k in _PACOTES.keys() & deps.keys())
    return True


def _classificar(arquivo, sinais):
    nome = arquivo.name
    minusculo = nome.lower()
    extensao = minusculo.rpartition(".")[2]
    pasta = arquivo.parent.name
    tecnologia = sinais["tecnologias"]
    manifesto = "*.csproj" if extensao == "csproj" else nome
    if manifesto in _MANIFESTOS:
        tec, gerenciador = _MANIFESTOS[manifesto]
        sinais["manifestos"].add(manifesto)
        tecnologia.add(tec)
        if gerenciador:
            sinais["gerenciadores"].add(gerenciador)
    if nome in _LOCKS:
        sinais["lockfiles"].add(nome)
        sinais["gerenciadores"].add(_LOCKS[nome])
    if nome in _CONFIG:
        tecnologia.add(_CONFIG[nome])
    if nome == "package.json":
        tecnologia.add("Node.js")
    if pasta == "supabase" and nome == "config.toml":
        tecnologia.add("Supabase")
    base, _, sufixo = nome.partition(".config.")
    if base in _FRAMEWORKS and sufixo in {"ts", "js", "cjs", "mjs", "mts", "cts", "json"}:
        tecnologia.add(_FRAMEWORKS[base])
    if nome in _CI:
        sinais["ci"].add(_CI[nome])
    if extensao in {"yml", "yaml"}:
        if pasta == "workflows" and arquivo.parent.parent.name == ".github":
            sinais["ci"].add("GitHub Actions")
        if pasta == ".circleci" and nome == "config.yml":
            sinais["ci"].add("CircleCI")
    if extensao == "webmanifest" or nome in {"manifest.json", "manifest.webmanifest"}:
        sinais["pwa"].add("Possível manifesto web")
    if nome in {"service-worker.js", "service-worker.ts", "sw.js", "sw.ts"}:
        sinais["pwa"].add("Possível service worker")
    if pasta == "Flutter" and nome == "AppFrameworkInfo.plist":
        tecnologia.add("Flutter")
    if nome == "project.pbxproj" and pasta.endswith(".xcodeproj"):
        tecnologia.add("Xcode")
        if "ios" in arquivo.parts:
            tecnologia.add("iOS")
    if extensao in _LINGUAGENS and "." in nome:
        linguagem = _LINGUAGENS[extensao]
        tecnologia.add(linguagem)
        stem = arquivo.stem.lower()
        if (pasta.lower() in {"tests", "__tests__", "test", "spec", "e2e", "androidtest"}
                or stem == "test" or stem.startswith("test_")
                or stem.endswith((".test", ".spec", ".cy", "_test", "_spec"))
                or arquivo.stem.endswith(("Test", "Tests"))):
            sinais["testes"].add(f"Arquivos de teste em {linguagem}")


def inventario(raiz):
    """Resume indícios em uma cópia local estável, sem instalar ou executar o projeto."""
    inicio, dispositivo = _pasta_local(raiz)
    sinais = {k: set() for k in ("manifestos", "tecnologias", "gerenciadores",
                                  "lockfiles", "testes", "ci", "pwa", "nativo")}
    contagens = dict(pastas=0, entradas=0, arquivos=0, pastas_ignoradas=0, vinculos=0,
                     erros_de_acesso=0, pacotes_lidos=0, pacotes_nao_lidos=0)
    limites = set()
    pendentes = [(inicio, 0)]
    while pendentes:
        pasta, nivel = pendentes.pop()
        try:
            info = pasta.lstat()
            if _vinculo(info) or info.st_dev != dispositivo or not stat.S_ISDIR(info.st_mode):
                contagens["vinculos"] += 1
                continue
            with os.scandir(pasta) as itens:
                contagens["pastas"] += 1
                for item in itens:
                    if contagens["entradas"] >= MAX_ENTRADAS:
                        limites.add("entradas")
                        pendentes.clear()
                        break
                    contagens["entradas"] += 1
                    try:
                        info = item.stat(follow_symlinks=False)
                    except OSError:
                        contagens["erros_de_acesso"] += 1
                        continue
                    if _vinculo(info):
                        contagens["vinculos"] += 1
                    elif stat.S_ISDIR(info.st_mode):
                        if item.name.lower() in _IGNORAR:
                            contagens["pastas_ignoradas"] += 1
                        elif nivel >= MAX_PROFUNDIDADE:
                            limites.add("profundidade")
                        elif contagens["pastas"] + len(pendentes) >= MAX_PASTAS:
                            limites.add("pastas")
                        else:
                            pendentes.append((Path(item.path), nivel + 1))
                    elif stat.S_ISREG(info.st_mode):
                        contagens["arquivos"] += 1
                        arquivo = Path(item.path)
                        _classificar(arquivo.relative_to(inicio), sinais)
                        if item.name != "package.json":
                            continue
                        lido = False
                        if contagens["pacotes_lidos"] + contagens["pacotes_nao_lidos"] >= MAX_PACOTES:
                            limites.add("quantidade de pacotes")
                        elif info.st_size > MAX_BYTES:
                            limites.add("tamanho de pacote")
                        else:
                            try:
                                lido = _pacote(arquivo, sinais)
                            except (OSError, ValueError, RecursionError):
                                pass
                        contagens["pacotes_lidos" if lido else "pacotes_nao_lidos"] += 1
        except OSError:
            if nivel == 0:
                raise ValueError("Não foi possível listar a pasta local.") from None
            contagens["erros_de_acesso"] += 1

    sinais["nativo"] = sinais["tecnologias"] & _NATIVO
    sinais["pwa"].update(sinais["tecnologias"] & {"Vite PWA", "Next PWA", "Workbox"})
    limitacoes = [
        "Indícios por nomes conhecidos e dependências declaradas em package.json. "
        "A ausência de um sinal não descarta a tecnologia.",
        "A triagem não executa testes, não confirma funcionamento e não aprova controles.",
        "Use uma cópia local estável. Links, junções e pastas geradas ficam fora da análise.",
    ]
    if limites:
        limitacoes.append("Varredura parcial por limite de " + ", ".join(sorted(limites)) + ".")
    if contagens["erros_de_acesso"]:
        limitacoes.append("Houve entradas inacessíveis durante a varredura.")
    if contagens["pacotes_nao_lidos"]:
        limitacoes.append("Alguns arquivos package.json foram ignorados ou não puderam ser interpretados.")
    parcial = bool(limites or contagens["erros_de_acesso"] or contagens["pacotes_nao_lidos"])
    return {**{k: sorted(v) for k, v in sinais.items()}, "contagens": contagens,
            "parcial": parcial, "limitacoes": limitacoes}
