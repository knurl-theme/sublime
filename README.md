# Knurl for Sublime Text, bat and delta

Mid-century modernism for the working desk. A color scheme for [Sublime Text](https://www.sublimetext.com), [bat](https://github.com/sharkdp/bat) and [delta](https://github.com/dandavison/delta), in light and dark.

<a href="https://knurl-theme.github.io">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/poster-dark.webp">
    <img src="docs/screenshots/poster-light.webp" alt="Sublime Text in Knurl Poster">
  </picture>
</a>

## Sublime Text

With [Package Control](https://packagecontrol.io), run **Package Control: Add Repository** with `https://github.com/knurl-theme/sublime`, then **Package Control: Install Package** and choose `sublime`. Package Control keeps it up to date.

Then run **UI: Select Color Scheme**, choose **Auto**, and pick a Knurl theme for light and one for dark. Sublime Text follows your system between them.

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

delta reads bat's themes, so install them for bat first. Then download Knurl's delta settings, which also color added and removed lines from the palette:

```sh
mkdir -p ~/.config/delta && curl -fsSL -o ~/.config/delta/knurl.gitconfig https://github.com/knurl-theme/sublime/releases/latest/download/knurl.gitconfig
```

Include them in `~/.gitconfig` and choose a theme:

```ini
[include]
    path = ~/.config/delta/knurl.gitconfig
[delta]
    features = knurl-poster-dark
```

Each theme is a feature named like `knurl-brass-light`.

## Themes

Poster, Brass, Enamel and Patina. Each theme's main color is used for keywords, links and the selection. The other code colors are the same in all four.

## Develop

Edit the files in `src` and run `python3 build.py`. It writes the Sublime Text color schemes to `color-schemes`, the same themes as `.tmTheme` files for bat and delta to `themes`, and delta's settings to `delta`. The colors come from the [Knurl palette](https://github.com/knurl-theme/palette), so change them there. GitHub rebuilds the themes from the palette and publishes the release.

## License

[MIT](LICENSE)
