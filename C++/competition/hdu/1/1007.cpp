#include <iostream>
#include <vector>
#include <stack>
#include <climits>

#define endl '\n'

using namespace std;

typedef long long LL;

void solve() {
    int N;
    cin >> N;

    vector<LL> A(N + 1);
    for (int i = 1; i <= N; i++) cin >> A[i];

    vector<vector<int>> g(N + 1);
    for (int i = 0; i < N - 1; i++) {
        int u, v;
        cin >> u >> v;
        g[u].push_back(v);
        g[v].push_back(u);
    }


    vector<int> parent(N + 1, 0);
    vector<int> order;
    order.reserve(N);

    stack<int> st;
    st.push(1);
    parent[1] = -1;
    while (!st.empty()) {
        int u = st.top();
        st.pop();
        order.push_back(u);
        for (int v : g[u]) {
            if (v == parent[u]) continue;
            parent[v] = u;
            st.push(v);
        }
    }

    vector<LL> sub_sum(N + 1, 0);
    vector<int> sub_sz(N + 1, 0);
    vector<LL> ratio_floor(N + 1, 0);
    vector<LL> ans(N + 1, 0);


    for (int i = N - 1; i >= 0; i--) {
        int u = order[i];
        sub_sum[u] += A[u];
        sub_sz[u] += 1;

        LL best = LLONG_MAX;
        for (int v : g[u]) {
            if (v == parent[u]) continue;

            sub_sum[u] += sub_sum[v];
            sub_sz[u] += sub_sz[v];
            if (ans[v] < best) best = ans[v];
        }

        ratio_floor[u] = sub_sum[u] / sub_sz[u];
        if (ratio_floor[u] < best) best = ratio_floor[u];
        ans[u] = best;
    }

    for (int i = 1; i <= N; i++) {
        if (i > 1) cout << ' ';
        cout << ans[i];
    }
    cout << endl;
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