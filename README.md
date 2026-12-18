<!-- 見出しと内容を別の行に分ける。見出しの高さは揃えたまま、高さの異なる画像を縦中央に揃えるため。
     レイアウト用の表なので th は使わない（支援技術がデータ表として列見出しを読み上げるため）。
     GitHub は偶数行（tr:nth-child(2n)）に背景色を付けるので、各行を別の tbody に入れてどちらも 1 行目にする -->
# こんにちは :wave:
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
        <!-- now-playing-embed の実例。表示のたびに Worker が作るので、画像をこのリポジトリに置かない。
             picture で分けると、OS の設定ではなく GitHub のテーマに合う。
             列に入るとカードは縮むが、表示された大きさに合わせてカード側が配置を切り替え、
             Spotify のロゴを下限（70px）未満では出さない -->
        <a href="https://now-playing-embed.sh1n1230.workers.dev/open">
          <picture>
            <source media="(prefers-color-scheme: dark)" srcset="https://now-playing-embed.sh1n1230.workers.dev/badge.svg?theme=dark" />
            <img src="https://now-playing-embed.sh1n1230.workers.dev/badge.svg?theme=light" alt="Spotify で再生中の曲、または最後に聴いた曲" />
          </picture>
        </a>
      </td>
      <td valign="middle" align="center">
        <img src="./assets/metrics/languages.svg" alt="GitHub のリポジトリでよく使っている言語の割合（HTML と CSS を除く。毎日自動更新）" />
      </td>
    </tr>
  </tbody>
</table>
