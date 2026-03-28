// teamname:猫尾草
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
    int n;
    cin >> n;
    vector<int> a(n + 1), b(n + 1);
    for (int i = 1; i <= n; i ++ ) {
        cin >> a[i];
    }
    for (int i = 1; i <= n; i ++ ) {
        if (a[i] <= n && !b[a[i]]) {
            b[a[i]] ++ ;
        }
    }
    int ans = 0;
    for (int i = 1; i <= n; i ++ ) {
        if (b[i]) ans ++ ;
    }
    
    cout << ans << endl;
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