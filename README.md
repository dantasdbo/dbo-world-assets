# DBO World Assets

Original `.pak` archives of the **DBO World** client, the password to open them, and
`dbopak.py`, a tiny tool to unpack and repack them.

- [English](#english)
- [Português](#português)
- [Español](#español)

```
PAK KEY:  NZYGLTAJF69IS2ARV6RPMC55PELLH8UYNJ39RY8
```

---

## English

### What is here

| Where | What |
|---|---|
| `dbopak.py` | Pack / unpack tool (Python 3, one file) |
| `manifests/*.tsv` | Full file list of every index: `unit  size  offset  name` |
| [Releases](../../releases) | The `.pak` files themselves, one release per type |

The `.pak` files are too big for git (about 15 GB), so they are published as **Release assets**:

| Release | Contents |
|---|---|
| `pak-tex` | `tex.pak` + `tex0..243.pak` (textures: dds, png, bmp) |
| `pak-obj` | `obj.pak` + `obj0..189.pak` (models: dff, anm, effects) |
| `pak-ter` | `ter.pak` + `ter0..200.pak` (worlds / maps) |
| `pak-sound` | `sound.pak` + `sound0..98.pak` |
| `pak-flash` | `flash.pak` + `flash0..48.pak` (Scaleform UI) |
| `pak-misc` | `gui`, `lang`, `prop`, `scr`, `tbl` and `-lang0.pak` |
| `pak-lang-pt_BR` | `lang/pt_BR/tbl*.pak` (Portuguese tables) |

Put every file of a type in the same folder: the index (`tex.pak`) needs its units (`tex0.pak`, `tex1.pak`, ...) next to it.

### Format

- `<type>.pak` is the **index**. It is encrypted with **DES-ECB**.
- `<type>N.pak` are the **units**. They hold the raw files, not encrypted.
- Each index entry is 140 bytes, little endian:

| Offset | Size | Field |
|---|---|---|
| 0 | 1 | unit (low byte) |
| 1 | 128 | file name, e.g. `.\texture\gui\icon\i_lot_giftbox.png`, zero terminated |
| 129 | 1 | unit (high byte) |
| 130 | 2 | padding |
| 132 | 4 | size |
| 136 | 4 | offset inside `<type><unit>.pak` |

- **Key:** the password above is folded into 8 bytes with XOR (character `i` goes to byte `i % 8`, at most 40 characters) and that is the DES key. Unlike the Taiwan 2.0 client, the password is **not** hashed with MD5 first.
- The index is padded with 1 to 8 zero bytes before it is encrypted.

### Install

```
pip install pycryptodome
```

### Use

```
# list an index (optional glob filter)
python dbopak.py list pak/tex.pak --filter "*xmas*"

# extract everything (or only what matches the filter)
python dbopak.py unpack pak/obj.pak out/ --filter "*xmas*"

# build a new index + units from a folder
#   out/texture/... becomes .\texture\... inside the pak
python dbopak.py pack out/ tex new_pak/
```

Options:

- `--key KEY`: another password (default: the DBO World key).
- `--md5`: the password is hashed with MD5 first (Taiwan 2.0 style clients).
- `pack --unit-mb N`: unit size in MB (default 20, like the original).

`pack` writes `<type>.pak` plus `<type>0.pak`, `<type>1.pak`, ... The result can be read by the client and by `unpack`.

---

## Português

### O que tem aqui

| Onde | O quê |
|---|---|
| `dbopak.py` | Ferramenta para empacotar / desempacotar (Python 3, um arquivo) |
| `manifests/*.tsv` | Lista completa de cada índice: `unit  size  offset  name` |
| [Releases](../../releases) | Os próprios arquivos `.pak`, um release por tipo |

Os `.pak` são grandes demais para o git (cerca de 15 GB), então estão publicados como **assets dos Releases**:

| Release | Conteúdo |
|---|---|
| `pak-tex` | `tex.pak` + `tex0..243.pak` (texturas: dds, png, bmp) |
| `pak-obj` | `obj.pak` + `obj0..189.pak` (modelos: dff, anm, efeitos) |
| `pak-ter` | `ter.pak` + `ter0..200.pak` (mundos / mapas) |
| `pak-sound` | `sound.pak` + `sound0..98.pak` |
| `pak-flash` | `flash.pak` + `flash0..48.pak` (interface Scaleform) |
| `pak-misc` | `gui`, `lang`, `prop`, `scr`, `tbl` e `-lang0.pak` |
| `pak-lang-pt_BR` | `lang/pt_BR/tbl*.pak` (tabelas em português) |

Coloque todos os arquivos de um tipo na mesma pasta: o índice (`tex.pak`) precisa das suas unidades (`tex0.pak`, `tex1.pak`, ...) ao lado.

### Formato

- `<tipo>.pak` é o **índice**. Ele é criptografado com **DES-ECB**.
- `<tipo>N.pak` são as **unidades**. Guardam os arquivos crus, sem criptografia.
- Cada entrada do índice tem 140 bytes, little endian:

| Offset | Tamanho | Campo |
|---|---|---|
| 0 | 1 | unidade (byte baixo) |
| 1 | 128 | nome, ex. `.\texture\gui\icon\i_lot_giftbox.png`, terminado em zero |
| 129 | 1 | unidade (byte alto) |
| 130 | 2 | preenchimento |
| 132 | 4 | tamanho |
| 136 | 4 | offset dentro de `<tipo><unidade>.pak` |

- **Chave:** a senha acima é dobrada em 8 bytes com XOR (o caractere `i` vai para o byte `i % 8`, no máximo 40 caracteres) e isso é a chave DES. Diferente do cliente Taiwan 2.0, a senha **não** passa por MD5 antes.
- O índice recebe de 1 a 8 bytes zero no final antes de ser criptografado.

### Instalação

```
pip install pycryptodome
```

### Uso

```
# listar um índice (filtro glob opcional)
python dbopak.py list pak/tex.pak --filter "*xmas*"

# extrair tudo (ou só o que bate com o filtro)
python dbopak.py unpack pak/obj.pak out/ --filter "*xmas*"

# montar um índice + unidades novos a partir de uma pasta
#   out/texture/... vira .\texture\... dentro do pak
python dbopak.py pack out/ tex new_pak/
```

Opções:

- `--key CHAVE`: outra senha (padrão: a chave do DBO World).
- `--md5`: a senha passa por MD5 antes (clientes estilo Taiwan 2.0).
- `pack --unit-mb N`: tamanho de cada unidade em MB (padrão 20, igual ao original).

`pack` grava `<tipo>.pak` mais `<tipo>0.pak`, `<tipo>1.pak`, ... O resultado pode ser lido pelo cliente e pelo `unpack`.

---

## Español

### Qué hay acá

| Dónde | Qué |
|---|---|
| `dbopak.py` | Herramienta para empaquetar / desempaquetar (Python 3, un solo archivo) |
| `manifests/*.tsv` | Lista completa de cada índice: `unit  size  offset  name` |
| [Releases](../../releases) | Los archivos `.pak` en sí, un release por tipo |

Los `.pak` son demasiado grandes para git (unos 15 GB), así que están publicados como **assets de Releases**:

| Release | Contenido |
|---|---|
| `pak-tex` | `tex.pak` + `tex0..243.pak` (texturas: dds, png, bmp) |
| `pak-obj` | `obj.pak` + `obj0..189.pak` (modelos: dff, anm, efectos) |
| `pak-ter` | `ter.pak` + `ter0..200.pak` (mundos / mapas) |
| `pak-sound` | `sound.pak` + `sound0..98.pak` |
| `pak-flash` | `flash.pak` + `flash0..48.pak` (interfaz Scaleform) |
| `pak-misc` | `gui`, `lang`, `prop`, `scr`, `tbl` y `-lang0.pak` |
| `pak-lang-pt_BR` | `lang/pt_BR/tbl*.pak` (tablas en portugués) |

Poné todos los archivos de un tipo en la misma carpeta: el índice (`tex.pak`) necesita sus unidades (`tex0.pak`, `tex1.pak`, ...) al lado.

### Formato

- `<tipo>.pak` es el **índice**. Está cifrado con **DES-ECB**.
- `<tipo>N.pak` son las **unidades**. Guardan los archivos crudos, sin cifrar.
- Cada entrada del índice ocupa 140 bytes, little endian:

| Offset | Tamaño | Campo |
|---|---|---|
| 0 | 1 | unidad (byte bajo) |
| 1 | 128 | nombre, p. ej. `.\texture\gui\icon\i_lot_giftbox.png`, terminado en cero |
| 129 | 1 | unidad (byte alto) |
| 130 | 2 | relleno |
| 132 | 4 | tamaño |
| 136 | 4 | offset dentro de `<tipo><unidad>.pak` |

- **Clave:** la contraseña de arriba se pliega en 8 bytes con XOR (el carácter `i` va al byte `i % 8`, hasta 40 caracteres) y eso es la clave DES. A diferencia del cliente Taiwan 2.0, la contraseña **no** pasa antes por MD5.
- Al índice se le agregan de 1 a 8 bytes en cero al final antes de cifrarlo.

### Instalación

```
pip install pycryptodome
```

### Uso

```
# listar un índice (filtro glob opcional)
python dbopak.py list pak/tex.pak --filter "*xmas*"

# extraer todo (o solo lo que coincida con el filtro)
python dbopak.py unpack pak/obj.pak out/ --filter "*xmas*"

# armar un índice + unidades nuevos desde una carpeta
#   out/texture/... queda como .\texture\... dentro del pak
python dbopak.py pack out/ tex new_pak/
```

Opciones:

- `--key CLAVE`: otra contraseña (por defecto: la clave de DBO World).
- `--md5`: la contraseña pasa antes por MD5 (clientes estilo Taiwan 2.0).
- `pack --unit-mb N`: tamaño de cada unidad en MB (por defecto 20, igual que el original).

`pack` escribe `<tipo>.pak` más `<tipo>0.pak`, `<tipo>1.pak`, ... El resultado lo puede leer el cliente y también `unpack`.
