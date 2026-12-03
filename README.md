<div align="center">
  <a href="https://sh1n1230.github.io/Portfolio/">
    <img src="https://img.shields.io/badge/Portfolio%20Classic-0078D4?style=flat-square&logo=googlechrome&logoColor=white" alt="Portfolio Classic" />
  </a>
  <a href="https://sh1n1230-dev.vercel.app/ja">
    <img src="https://img.shields.io/badge/Portfolio%20Preview-000000?style=flat-square&logo=vercel&logoColor=white" alt="Portfolio Preview" />
  </a>
  <a href="https://www.kaggle.com/sh1n1230">
    <img src="https://img.shields.io/badge/Kaggle-20BEFF?style=flat-square&logo=kaggle&logoColor=white" alt="Kaggle" />
  </a>
</div>

<br>

<!-- 見出しと内容を別の行に分ける。見出しの高さは揃えたまま、高さの異なる画像を縦中央に揃えるため。
     レイアウト用の表なので th は使わない（支援技術がデータ表として列見出しを読み上げるため）。
     GitHub は偶数行（tr:nth-child(2n)）に背景色を付けるので、各行を別の tbody に入れてどちらも 1 行目にする -->
<table width="100%">
  <tbody>
    <tr>
      <td width="33%" align="center">
        <h2><img src="./assets/titles/github-stats.svg" alt="GitHub Stats" /></h2>
      </td>
      <td width="33%" align="center">
        <h2><img src="./assets/titles/coup-de-coeur.svg" alt="Coup de Cœur" /></h2>
      </td>
      <td width="33%" align="center">
        <h2><img src="./assets/titles/languages.svg" alt="Languages" /></h2>
      </td>
    </tr>
  </tbody>
  <tbody>
    <tr>
      <td valign="middle" align="center">
        <img src="./assets/metrics/classic.svg" alt="GitHub のプロフィール指標（参加リポジトリ数、リリース数、フォロワー数など。毎日自動更新）" />
      </td>
      <td valign="middle" align="center">
        <!-- SpotifyEmbedded の実例として、常に最新の画像を外部から直接読み込む。
             ranking-top3.svg はダーク専用の配色なので、ライトテーマでは ranking-top3-light.svg に切り替える。
             上位3曲版は SpotifyEmbedded の Variables RANKING_EXTRA_COUNTS=3 で出力される -->
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="https://sh1n1230.github.io/SpotifyEmbedded/ranking-top3.svg" />
          <img src="https://sh1n1230.github.io/SpotifyEmbedded/ranking-top3-light.svg" alt="Spotify の直近4週間の再生ランキング。上位3曲とランキング全体のムード要約" />
        </picture>
      </td>
      <td valign="middle" align="center">
        <img src="./assets/metrics/languages.svg" alt="GitHub のリポジトリでよく使っている言語の割合（HTML と CSS を除く。毎日自動更新）" />
      </td>
    </tr>
  </tbody>
</table>
