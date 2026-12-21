# Knurl for Sublime Text, bat and delta

Mid-century modernism for the working desk. A color scheme for [Sublime Text](https://www.sublimetext.com), [bat](https://github.com/sharkdp/bat) and [delta](https://github.com/dandavison/delta), in light and dark.

## Sublime Text

With [Package Control](https://packagecontrol.io), run **Package Control: Add Repository** with `https://github.com/knurl-theme/sublime`, then **Package Control: Install Package** and choose `sublime`. Package Control keeps it up to date.

Then choose one for light and one for dark in **Settings**, and Sublime Text follows your system between them:

```json
"color_scheme": "auto",
"light_color_scheme": "Knurl Poster Light.tmTheme",
"dark_color_scheme": "Knurl Poster Dark.tmTheme",
```

## bat

Download the themes into bat's theme folder and rebuild its cache:

```sh
mkdir -p "$(bat --config-dir)/themes" && curl -fsSL https://github.com/knurl-theme/sublime/releases/latest/download/knurl.tar.gz | tar -xz -C "$(bat --config-dir)/themes" && bat cache --build
```

Then choose one for light and one for dark in `$(bat --config-dir)/config`:

```sh
--theme-light="Knurl Poster Light"
--theme-dark="Knurl Poster Dark"
```

## delta

delta reads bat's themes, so install them for bat first. Then choose one in `~/.gitconfig`:

```ini
[delta]
    syntax-theme = Knurl Poster Dark
```

## Themes

Poster, Brass, Enamel and Patina. Each theme's main color is used for keywords, links and the selection. The other code colors are the same in all four.

## Develop

Edit the files in `src` and run `python3 build.py`. The colors come from the [Knurl palette](https://github.com/knurl-theme/palette), so change them there. GitHub rebuilds the themes from the palette and publishes the release.

## License

[MIT](LICENSE)
