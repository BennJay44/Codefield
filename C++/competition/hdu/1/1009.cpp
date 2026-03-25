#include <iostream>
#include <vector>
#include <algorithm>
#include <queue>

#define endl '\n'

using namespace std;

struct Vec {
    int x, y;
};

void solve() {
    int k;
    cin >> k;

    vector<Vec> v(k);
    for (int i = 0; i < k; i++) cin >> v[i].x >> v[i].y;

    for (int i = 0; i < k; i++) {
        if (v[i].x == 0 && v[i].y == 0) {
            cout << 1 << endl;
            return;
        }
    }


    const int B = 60;
    const int W = 2 * B + 1;
    const int S = W * W;
    const int INF = 1e9;

    auto id = [&](int x, int y) {
        return (x + B) * W + (y + B);
    };

    vector<int> dist(S, INF);
    queue<int> q;

    int origin = id(0, 0);
    dist[origin] = 0;
    q.push(origin);


    while (!q.empty()) {
        int cur = q.front();
        q.pop();

        int x = cur / W - B;
        int y = cur % W - B;

        for (const auto &e : v) {
            int px = x - e.x;
            int py = y - e.y;
            if (px < -B || px > B || py < -B || py > B) continue;

            int pre = id(px, py);
            if (dist[pre] != INF) continue;
            dist[pre] = dist[cur] + 1;
            q.push(pre);
        }
    }

    int ans = INF;

    for (const auto &e : v) {
        if (e.x < -B || e.x > B || e.y < -B || e.y > B) continue;
        int s = id(e.x, e.y);
        if (dist[s] == INF) continue;
        ans = min(ans, 1 + dist[s]);
    }

    if (ans == INF) cout << -1 << endl;
    else cout << ans << endl;

}
    

int main() {
    ios::sync_with_stdio(false);
    cin.tie(0);
    cout.tie(0);

    int T = 1;
    cin >> T;

    while (T--) {
        solve();
    }

    return 0;
}