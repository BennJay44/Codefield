#include <iostream>
#include <vector>
#include <numeric>

#define endl '\n'

using namespace std;

typedef long long LL;

// 每个数的gcd代表每个数至少自己有一个最小的因子
// 而如果需要找到两个数的最小gcd，那么就要在两个数之间的各个边找到数来满足条件
// 而因为必须满足最小的因子，不妨为每个数创建一个需要有的因子的乘积，然后查询时主要找到乘积之间的gcd即可

void solve() {
    int N, M, Q;
    cin >> N >> M >> Q;

    vector<LL> must_have(N + 1, 1);

    auto lcm_ll = [&](LL a, LL b) -> LL {
        return a / std::gcd(a, b) * b;
    };

    for (int i = 0; i < M; i++) {
        int x, y, g;
        cin >> x >> y >> g;

        must_have[x] = lcm_ll(must_have[x], g);
        must_have[y] = lcm_ll(must_have[y], g);
    }

    for (int i = 0; i < Q; i++) {
        int x, y;
        cin >> x >> y;

        cout << std::gcd(must_have[x], must_have[y]) << endl;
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