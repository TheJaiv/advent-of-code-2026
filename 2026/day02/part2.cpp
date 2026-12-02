// Local build: g++ -std=c++23 -O2 -Wall -Wextra -DLOCAL template.cpp -o a
// Judge build: no -DLOCAL, so all dbg() calls compile to nothing.
#include <bits/stdc++.h>
using namespace std;
#define frg for (int i = 0; i < n; i++)
#define frr(i, a, b) for (int i = a; i < b; i++)
#define inp_vec(n)                                                             \
  vector<ll> v(n);                                                             \
  frg { cin >> v[i]; }
using ll = long long;
using vi = vector<int>;
using vll = vector<ll>;
using pll = pair<ll, ll>;

const ll MOD = 1e9 + 7;
const ll INF = 1e18;
#define all(x) (x).begin(), (x).end()
#define rall(x) (x).rbegin(), (x).rend()
#define sz(x) (int)(x).size()
int N = 1e9;

template <typename T> istream &operator>>(istream &in, vector<T> &v) {
  for (auto &x : v)
    in >> x;
  return in;
}

long long getSmallestPrimeFactor(long long n) {
  if (n < 2)
    return -1;
  if (n % 2 == 0)
    return 2;
  for (long long i = 3; i * i <= n; i += 2) {
    if (n % i == 0) {
      return i;
    }
  }
  return n;
}
long long gcd(long long a, long long b) {
  while (b != 0) {
    long long temp = b;
    b = a % b;
    a = temp;
  }
  return a;
}

long long lcm(long long a, long long b) {
  if (a == 0 || b == 0)
    return 0;

  return (a / gcd(a, b)) * b;
}

map<long long, int> getPrimeFactors(long long n) {
  map<long long, int> factors;

  for (long long i = 2; i * i <= n; ++i) {
    while (n % i == 0) {
      factors[i]++;
      n /= i;
    }
  }
  if (n > 1)
    factors[n]++;
  return factors;
}

set<long long> getDivisors(long long n) {
  set<long long> divisors;

  if (n < 1)
    return divisors;

  for (long long i = 1; i * i <= n; ++i) {
    if (n % i == 0) {
      divisors.insert(i);
      divisors.insert(n / i);
    }
  }

  return divisors;
}

bool isPrime(int n) {

  if (n <= 1)
    return false;

  if (n == 2)
    return true;

  if (n % 2 == 0)
    return false;

  for (int i = 3; i * i <= n; i += 2) {
    if (n % i == 0)
      return false;
  }

  return true;
}
long long nCr(int n, int r) {

  if (r < 0 || r > n)
    return 0;
  if (r == 0 || r == n)
    return 1;

  if (r > n - r) {
    r = n - r;
  }

  long long ans = 1;
  for (int i = 1; i <= r; i++) {
    ans *= (n - r + i);
    ans /= i;
  }
  return ans;
}
ll modpow(ll a, ll b, ll MOD) {
  ll res = 1;
  while (b) {
    if (b & 1)
      res = res * a % MOD;
    a = a * a % MOD;
    b >>= 1;
  }
  return res;
}

#ifdef LOCAL
// Prints pairs, vectors, sets, maps, and any nesting of them.
template <class A, class B>
ostream &operator<<(ostream &os, const pair<A, B> &p);

template <class T, class = decltype(begin(declval<T>())),
          class = enable_if_t<!is_same_v<T, string>>>
ostream &operator<<(ostream &os, const T &c) {
  os << "{";
  bool first = true;
  for (auto &x : c) {
    if (!first)
      os << ", ";
    first = false;
    os << x;
  }
  return os << "}";
}

template <class A, class B>
ostream &operator<<(ostream &os, const pair<A, B> &p) {
  return os << "(" << p.first << ", " << p.second << ")";
}

void dbg_out() { cerr << endl; }
template <class H, class... T> void dbg_out(const H &h, const T &...t) {
  cerr << " " << h;
  dbg_out(t...);
}
// Usage: dbg(x, v, mp);  ->  [x, v, mp]: 5 {1, 2, 3} {(1, 2), (3, 4)}
#define dbg(...) cerr << "[" << #__VA_ARGS__ << "]:", dbg_out(__VA_ARGS__)
#else
#define dbg(...)
#endif

void solve() {
  string a;
  cin >> a;
  unordered_map<char, ll> dic;
  for (auto &x : a) {
    dic[x]++;
  }
  unordered_map<char, int> b = {{'r', 1}, {'o', 2}, {'y', 3},
                                {'g', 4}, {'b', 5}, {'v', 6}};
unordered_map<int, char> h = {{1, 'r'}, {2, 'o'}, {3, 'y'}, {4, 'g'}, {5, 'b'}, {6, 'v'}};

  vector<char> f = {'r', 'o', 'y', 'g', 'b', 'v'};
  int current = 1;
  int distance = 1;
  for(int i = 0 ; i < a.size() ; i++) {
    dbg(distance , dic , current );
    int d = current;
    int next;
    if (dic[h[d]] > 0) {
      next = d;
      dic[h[d]]--;
    } else {
      int flag = 0;
      for (int i = d - 2; i >= 0; i--) {
        if (dic[f[i]] > 0) {
          flag = 1;
          next = b[f[i]];
          dic[f[i]]--;
          break;
        }
      }
      if (flag == 0) {
        for (int i = 5; i >= 0; i--) {
          if (dic[f[i]] > 0) {
            flag = 1;
            next = b[f[i]];
            dic[f[i]]--;
            break;
          }
        }
      }
    }
    dbg(next);
    if(next > current){
        distance += next - current;
        current = next;
    }
    else{
        distance += 6 - current;
        distance += next;
        current = next;
    }
  }
  cout << distance -1<< "\n";
  

  // your code here
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);

  int t = 1;
  // cin >> t;
  while (t--)
    solve();
  return 0;
}
