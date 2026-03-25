#include <iostream>
#include <vector>
#include <set>

#define endl '\n'

using namespace std;

typedef long long LL;

// 首先我们可以改变一下问题，需要连续序列满足对k的余数不同，那么我们可以用前缀和的思想，转化为任意s[k]的modk值不重复
// 刚开始肯定是0被用了，后面就是1----k-1中挑选，我们要找到一个最小的ai满足题意，所以剩余的1---k-1肯定是越小越好
// 但是我们不能直接每次都选最小的，因为可能会有一些数被之前的数占用了，所以我们需要一个数据结构来维护剩余的数
// 

void solve() {
    int n, k;
    cin >> n >> k;

    // 如果n>=k，你怎么也找不到k个余数不同的了
    if (n >= k) {
        cout << -1 << endl;
        return;
    }

    set<int> unused; // set维护剩下可用的余数
    for (int r = 1; r < k; r++) unused.insert(r);

    vector<LL> ans;
    ans.reserve(n);

    LL prev = 0;   // a[i-1]的值
    int cur_r = 0;    // 前面用过的余数的值（s[i-1] mod k的值）

    for (int i = 1; i <= n; i++) {

        int s = int((prev % k + cur_r) % k);

        auto it = unused.upper_bound(s);

        int next_r;
        int d;
        if (it != unused.end()) {
            next_r = *it;
            d = next_r - s;  
        } else {
            next_r = *unused.begin();
            d = next_r + k - s;  
        }

        LL ai = prev + d;
        ans.push_back(ai);

        prev = ai;
        cur_r = next_r;
        unused.erase(next_r);
    }

    for (int i = 0; i < n; i++) {
        if (i) cout << ' ';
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