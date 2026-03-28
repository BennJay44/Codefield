// teamname:猫尾草
#include <bits/stdc++.h>
using namespace std;

// 1 1 1 .... 2 k + n -- > 和就是 k + 2n
// 积为2n + 2k 差为k

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int t;
    cin >> t;
    while (t--) {
        int n;
        long long k;
        cin >> n >> k;

        for (int i = 0; i < n - 2; ++i) {
            cout << 1 << ' ';
        }
        cout << 2 << ' ' << (k + n) << '\n';
    }

    return 0;
}

