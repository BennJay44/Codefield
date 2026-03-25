#include <iostream>
#include <string>
#include <cstring>
#include <vector>
#include <cmath>
#include <algorithm>
#include <map>

using namespace std;

typedef long long LL;
typedef pair<int, int> PII;

void solve() {
    int n;
    cin >> n;
    vector<int> a(n + 1);
    int maxx = 0;
    int sum = 0;
    for (int i = 1; i <= n; i ++ ) {
        int x;
        cin >> x;
        a[i] = x;
        if (x > maxx) {
            maxx = x;
            sum = 1;
        } else if (x == maxx) {
            sum ^= 1;
        }
    }


    if (sum == 0) {
        for (int i = 1; i <= n; i ++ ) {
            if (a[i] == maxx) {
                cout << 0;
            }
            else cout << 1;
        }
    } else {
        for (int i = 1; i <= n; i ++ ) {
            if (a[i] == maxx) {
                cout << 1;
            } else {
                cout << 0;
            }
        }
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