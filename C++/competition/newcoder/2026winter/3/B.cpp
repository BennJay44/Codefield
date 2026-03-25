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

int gcd(int a, int b) {
    return b ? gcd(b, a % b) : a;
}

void solve() {
    int n;
    cin >> n;
    bool flag = false;
    vector<int> a(n + 1);
    for (int i = 1; i <= n; i ++ ) cin >> a[i];
    n = min(n, 100);
    for (int i = 1; i < n; i ++ ) {
        for (int j = i + 1; j <= n; j ++ ) {
            if (gcd(a[i], a[j]) > 1) {
                cout << a[i] << ' ' << a[j] << endl;
                return;
            }
        }
    }
    cout << -1 << endl;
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