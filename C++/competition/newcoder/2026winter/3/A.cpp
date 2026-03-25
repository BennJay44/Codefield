#include <iostream>
#include <string>
#include <cstring>
#include <vector>
#include <cmath>
#include <algorithm>
#include <map>

#define endl '\n'

using namespace std;

typedef long long LL;
typedef pair<int, int> PII;

void solve() {
    int x;
    cin >> x;
    int l = 0, r = 10;
    while (l < r) {
        int mid = l + r + 1 >> 1;
        if (mid * mid <= x) l = mid;
        else r = mid - 1;
    }

    if (l * (l + 1) == x) {
        cout << "YES" << endl;
    } else {
        cout << "NO" << endl;
    }
}
    

int main() {
    ios::sync_with_stdio(false);
    cin.tie(0);
    cout.tie(0);

    int T = 1;
    // cin >> T;

    while (T--) {
        solve();
    }

    return 0;
}