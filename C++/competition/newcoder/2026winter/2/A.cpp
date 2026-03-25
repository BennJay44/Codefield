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
    LL a, b, c;
    cin >> a >> b >> c;
    LL x = (a + b + c) / 3;
    LL maxx = max({a, b, c});
    LL minn = min({a, b, c});
    if (minn < x || maxx - x > 1) {
        cout << "NO" << endl;
    } else {
        cout << "YES" << endl;
    }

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