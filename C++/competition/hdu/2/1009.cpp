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

/*
1 * 1 1
2 * 2 0
3 * 3 5
4 * 4 4

奇 * 偶 = /2
奇 * 奇 = /2 + 1
偶 * 偶 = (小的 - 2) * 大的 / 2
*/

void solve() {
    LL a, b;
    cin >> a >> b;
    if (a > b) swap(a, b);
    if (a & 1 && b & 1) {
        cout << a * b / 2 + 1 << endl;
    } else if (a & 1 || b & 1) {
        cout << a * b / 2 << endl;
    } else {
        cout << (b - 2) * a / 2 << endl;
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