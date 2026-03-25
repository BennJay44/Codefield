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
    int sum0 = 0, sum1 = 0;
    int n, m;
    cin >> n >> m;
    vector<vector<int>> a(n + 1, vector<int>(m + 1));
    string str;
    for (int i = 1; i <= n; i ++ ) {
        cin >> str;
        for (int j = 1; j <= m; j ++ ) {
            a[i][j] = str[j - 1] - '0';
            if (a[i][j] == 0) {
                sum0 ++ ;
            } else {
                sum1 ++ ;
            }
        }
    }
    for (int i = 1; i <= n; i ++ ) {
        for (int j = 1; j <= m; j ++ ) {
            if (a[i][j] == 0 && sum0 > 1) {
                cout << "Y";
            } else if (a[i][j] == 1 && sum1 > 1) {
                cout << "Y";
            } else {
                cout << "N";
            }
        }

        cout << endl;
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