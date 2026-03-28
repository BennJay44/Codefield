// teamname:猫尾草
#include <iostream>
#include <vector>
#include <deque>

using namespace std;


#define endl '\n'

typedef long long LL;

void solve() {
    int n;
    cin >> n;

    vector<LL> a(2 * n + 1, 0), pre(2 * n + 1, 0);
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
        a[i + n] = a[i];
    }

    for (int i = 1; i <= 2 * n; ++i) {
        pre[i] = pre[i - 1] + a[i];
    }

    deque<int> dq;
    for (int i = 1; i <= 2 * n; i ++ ) {
        while (!dq.empty() && pre[dq.back()] >= pre[i]) {
            dq.pop_back();
        }
        dq.push_back(i);
    }

    for (int i = 1; i <= n; i ++ ) {
        while (!dq.empty() && dq.front() < i) {
            dq.pop_front();
        }
        if (pre[dq.front()] >= pre[i - 1]) {
            cout << i << endl;
            return;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        solve();
    }

    return 0;
}