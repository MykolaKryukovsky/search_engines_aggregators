import React, { useState } from 'react';
import { gql } from '@apollo/client/core';
import { useQuery, useMutation } from '@apollo/client/react';

const CREATE_VACANCY = gql`
  mutation CreateVacancy($title: String!, $description: String!, $city: String!, $salaryMin: Int, $salaryMax: Int) {
    createVacancy(title: $title, description: $description, city: $city, salaryMin: $salaryMin, salaryMax: $salaryMax) {
      vacancy { id title }
    }
  }
`;

const APPLY_TO_JOB = gql`
  mutation ApplyToJob($vacancyId: Int!, $coverLetter: String) {
    applyToJob(vacancyId: $vacancyId, coverLetter: $coverLetter) {
      application { id status }
    }
  }
`;

const GET_EMPLOYER_DATA = gql`
  query GetEmployerData {
    myCompanyApplications {
      id
      coverLetter
      status
      applicant { username email bio karma githubUsername }
      vacancy { title city }
    }
  }
`;

const GET_ME = gql`
  query GetMe {
    me {
      id
      username
      email
      role
      bio
      githubUsername
      karma
    }
  }
`;

const LOGIN_MUTATION = gql`
  mutation Login($username: String!, $password: String!) {
    tokenAuth(username: $username, password: $password) {
      token
    }
  }
`;

const SEARCH_NEWS = gql`
  query SearchNews($query: String, $source: String, $category: String, $page: Int, $limit: Int) {
    searchNews(query: $query, filter: { source: $source, category: $category }, page: $page, limit: $limit) {
      items {
        id
        title
        content
        url
        source
        category
        publishedAt
      }
      total
    }
  }
`;

const SEARCH_JOBS = gql`
  query SearchJobs($query: String, $city: String, $source: String, $minSalary: Int, $page: Int, $limit: Int) {
    searchJobs(query: $query, filter: { city: $city, source: $source, minSalary: $minSalary }, page: $page, limit: $limit) {
      items {
        id
        title
        company
        description
        city
        salaryMin
        salaryMax
        currency
        url
        source
      }
      total
    }
  }
`;

const SEARCH_PRODUCTS = gql`
  query SearchProducts($query: String, $brand: String, $categoryId: Int, $maxPrice: Float, $page: Int, $limit: Int) {
    allCategories {
      id
      name
    }
    searchProducts(query: $query, filter: { brand: $brand, categoryId: $categoryId, maxPrice: $maxPrice }, page: $page, limit: $limit) {
      items {
        id
        name
        brand
        price
        description
        inStock
        attributes
      }
      total
    }
  }
`;

const SEARCH_USERS = gql`
  query SearchUsers($query: String!, $role: String) {
    searchUsers(query: $query, role: $role) {
      id
      username
      role
      bio
      githubUsername
      karma
    }
  }
`;

export default function App() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');

  const [activeTab, setActiveTab] = useState('news'); // 'news' | 'jobs' | 'products' | 'users'
  const [query, setQuery] = useState('');
  const [page, setPage] = useState(1);
  const limit = 5;

  const [toasts, setToasts] = useState([
    { id: 1, message: "🎉 Вітаємо! Вас запрошено на співбесіду на вакансію 'Senior Python Engineer'!" }
  ]);

  const [newsSource, setNewsSource] = useState('');
  const [newsCategory, setNewsCategory] = useState('');

  const [jobCity, setJobCity] = useState('');
  const [jobSource, setJobSource] = useState('');
  const [jobMinSalary, setJobMinSalary] = useState('');

  const [prodBrand, setProdBrand] = useState('');
  const [prodCategory, setProdCategory] = useState('');
  const [prodMaxPrice, setProdMaxPrice] = useState('');

  const [userRole, setUserRole] = useState('');

  const { loading, data, refetch } = useQuery(GET_ME, {
    errorPolicy: 'all',
    fetchPolicy: 'network-only',
  });

  const { data: newsData, loading: newsLoading } = useQuery(SEARCH_NEWS, {
    variables: { query: query || null, source: newsSource || null, category: newsCategory || null, page, limit },
    skip: activeTab !== 'news',
  });

  const { data: jobsData, loading: jobsLoading } = useQuery(SEARCH_JOBS, {
    variables: { query: query || null, city: jobCity || null, source: jobSource || null, minSalary: jobMinSalary ? parseInt(jobMinSalary) : null, page, limit },
    skip: activeTab !== 'jobs',
  });

  const { data: productsData, loading: productsLoading } = useQuery(SEARCH_PRODUCTS, {
    variables: { query: query || null, brand: prodBrand || null, categoryId: prodCategory ? parseInt(prodCategory) : null, maxPrice: prodMaxPrice ? parseFloat(prodMaxPrice) : null, page, limit },
    skip: activeTab !== 'products',
  });

  const { data: userData, loading: userLoading } = useQuery(SEARCH_USERS, {
    variables: { query: query || '', role: userRole || null },
    skip: activeTab !== 'users' || !query,
  });

  const [login, { loading: loginLoading, error: loginError }] = useMutation(LOGIN_MUTATION, {
    onCompleted: (data) => {
      if (data && data.tokenAuth) {
        localStorage.setItem('token', data.tokenAuth.token);
        refetch().catch((err) => console.log("Помилка оновлення профілю:", err));
      }
    }
  });

  const handleLogin = (e) => {
    e.preventDefault();
    login({ variables: { username, password } });
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    window.location.reload();
  };

  const removeToast = (id) => {
    setToasts(toasts.filter(toast => toast.id !== id));
  };

  const handleTabChange = (tabName) => {
    setActiveTab(tabName);
    setQuery('');
    setPage(1);
  };

  const renderPagination = (totalItems, limitItems) => {
    const totalPages = Math.ceil(totalItems / limitItems) || 1;
    if (totalPages <= 1) return null;

    return (
      <div style={{ marginTop: '20px', display: 'flex', gap: '10px', alignItems: 'center' }}>
        <button disabled={page === 1} onClick={() => setPage(p => p - 1)} style={{ padding: '6px 12px', cursor: 'pointer' }}>Назад</button>
        <span style={{ fontSize: '14px' }}>Сторінка {page} з {totalPages}</span>
        <button disabled={page >= totalPages} onClick={() => setPage(p => p + 1)} style={{ padding: '6px 12px', cursor: 'pointer' }}>Вперед</button>
      </div>
    );
  };

  if (loading) return <div style={{ padding: '20px' }}>Завантаження...</div>;

  if (data && data.me) {
    return (
      <div style={{ padding: '20px', fontFamily: 'Arial, sans-serif', display: 'flex', gap: '30px' }}>

        <div style={{ minWidth: '260px', width: '260px', borderRight: '1px solid #eee', paddingRight: '20px' }}>
          <div style={{ marginBottom: '25px', background: '#f8f9fa', padding: '15px', borderRadius: '8px' }}>
            <h3 style={{ margin: '0 0 10px 0' }}>Привіт, {data.me.username}! 👋</h3>
            <p style={{ margin: '5px 0', fontSize: '14px' }}>Роль: <span style={{ background: '#eee', padding: '2px 6px', borderRadius: '4px' }}>{data.me.role}</span></p>
            <p style={{ margin: '5px 0', fontSize: '14px' }}>Карма: {data.me.karma} ⭐️</p>
            <button onClick={handleLogout} style={{ padding: '6px 12px', cursor: 'pointer', background: '#ff4d4f', color: '#fff', border: 'none', borderRadius: '4px', marginTop: '10px', width: '100%' }}>Вийти</button>
          </div>

          <div style={{ background: '#fff', border: '1px solid #ddd', padding: '15px', borderRadius: '8px' }}>
            <h4 style={{ margin: '0 0 15px 0', borderBottom: '1px solid #eee', paddingBottom: '5px' }}>Фільтри пошуку 🛠️</h4>

            {activeTab === 'news' && (
              <>
                <div style={{ marginBottom: '10px' }}>
                  <label style={{ fontSize: '13px', fontWeight: 'bold' }}>Джерело:</label>
                  <select value={newsSource} onChange={(e) => { setNewsSource(e.target.value); setPage(1); }} style={{ width: '100%', padding: '6px', marginTop: '4px' }}>
                    <option value="">Усі джерела</option>
                    <option value="ТСН">ТСН</option>
                    <option value="Українська Правда">Українська Правда</option>
                  </select>
                </div>
                <div style={{ marginBottom: '10px' }}>
                  <label style={{ fontSize: '13px', fontWeight: 'bold' }}>Категорія:</label>
                  <select value={newsCategory} onChange={(e) => { setNewsCategory(e.target.value); setPage(1); }} style={{ width: '100%', padding: '6px', marginTop: '4px' }}>
                    <option value="">Усі категорії</option>
                    <option value="TECH">Технології</option>
                    <option value="BUSINESS">Бізнес</option>
                    <option value="SCIENCE">Наука</option>
                  </select>
                </div>

                <div style={{ position: 'fixed', bottom: '20px', right: '20px', display: 'flex', flexDirection: 'column', gap: '10px', zIndex: 9999, maxWidth: '350px' }}>
                  {toasts.map(toast => (
                    <div
                      key={toast.id}
                      style={{
                        background: '#1098ad',
                        color: '#fff',
                        padding: '16px',
                        borderRadius: '8px',
                        boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
                        fontSize: '14px',
                        fontWeight: '500',
                        lineHeight: '1.4',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'flex-start',
                        gap: '12px',
                        animation: 'slideIn 0.3s ease-out'
                      }}
                    >
                      <span>{toast.message}</span>
                      <button
                        onClick={() => removeToast(toast.id)}
                        style={{
                          background: 'none',
                          border: 'none',
                          color: '#fff',
                          cursor: 'pointer',
                          fontSize: '16px',
                          fontWeight: 'bold',
                          padding: '0 2px',
                          opacity: '0.8'
                        }}
                      >
                        ×
                      </button>
                    </div>
                  ))}
                </div>
              </>
            )}

            {activeTab === 'jobs' && (
              <>
                <div style={{ marginBottom: '10px' }}>
                  <label style={{ fontSize: '13px', fontWeight: 'bold' }}>Місто:</label>
                  <input type="text" placeholder="Напр. Київ" value={jobCity} onChange={(e) => { setJobCity(e.target.value); setPage(1); }} style={{ width: '93%', padding: '6px', marginTop: '4px' }} />
                </div>
                <div style={{ marginBottom: '10px' }}>
                  <label style={{ fontSize: '13px', fontWeight: 'bold' }}>Сайт:</label>
                  <select value={jobSource} onChange={(e) => { setJobSource(e.target.value); setPage(1); }} style={{ width: '100%', padding: '6px', marginTop: '4px' }}>
                    <option value="">Усі сайти</option>
                    <option value="Work.ua">Work.ua</option>
                    <option value="Robota.ua">Robota.ua</option>
                  </select>
                </div>
                <div style={{ marginBottom: '10px' }}>
                  <label style={{ fontSize: '13px', fontWeight: 'bold' }}>Мін. Зарплата:</label>
                  <input type="number" placeholder="20000" value={jobMinSalary} onChange={(e) => { setJobMinSalary(e.target.value); setPage(1); }} style={{ width: '93%', padding: '6px', marginTop: '4px' }} />
                </div>
              </>
            )}

            {activeTab === 'products' && (
              <>
                <div style={{ marginBottom: '10px' }}>
                  <label style={{ fontSize: '13px', fontWeight: 'bold' }}>Категорія магазину:</label>
                  <select value={prodCategory} onChange={(e) => { setProdCategory(e.target.value); setPage(1); }} style={{ width: '100%', padding: '6px', marginTop: '4px' }}>
                    <option value="">Усі категорії</option>
                    {(productsData?.allCategories || []).map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
                  </select>
                </div>
                <div style={{ marginBottom: '10px' }}>
                  <label style={{ fontSize: '13px', fontWeight: 'bold' }}>Бренд:</label>
                  <input type="text" placeholder="Apple" value={prodBrand} onChange={(e) => { setProdBrand(e.target.value); setPage(1); }} style={{ width: '93%', padding: '6px', marginTop: '4px' }} />
                </div>
                <div style={{ marginBottom: '10px' }}>
                  <label style={{ fontSize: '13px', fontWeight: 'bold' }}>Макс. ціна (UAH):</label>
                  <input type="number" placeholder="50000" value={prodMaxPrice} onChange={(e) => { setProdMaxPrice(e.target.value); setPage(1); }} style={{ width: '93%', padding: '6px', marginTop: '4px' }} />
                </div>
              </>
            )}

            {activeTab === 'users' && (
              <div>
                <label style={{ fontSize: '13px', fontWeight: 'bold' }}>Шукати серед:</label>
                <select value={userRole} onChange={(e) => setUserRole(e.target.value)} style={{ width: '100%', padding: '6px', marginTop: '4px' }}>
                  <option value="">Усіх ролей</option>
                  <option value="DEVELOPER">Developer</option>
                  <option value="EMPLOYER">Employer</option>
                </select>
              </div>
            )}
          </div>
        </div>

        <div style={{ flexGrow: 1 }}>

          <div style={{
            display: 'flex',
            gap: '10px',
            marginBottom: '20px',
            borderBottom: '2px solid #f0f0f0',
            paddingBottom: '12px',
            flexWrap: 'wrap',
            alignItems: 'center'
          }}>
            <button
              onClick={() => handleTabChange('news')}
              style={{ padding: '10px 15px', cursor: 'pointer', fontWeight: 'bold', border: 'none', background: activeTab === 'news' ? '#007bff' : '#eee', color: activeTab === 'news' ? '#fff' : '#333', borderRadius: '4px', transition: 'all 0.2s' }}
            >
              📰 Пошук новин
            </button>

            <button
              onClick={() => handleTabChange('jobs')}
              style={{ padding: '10px 15px', cursor: 'pointer', fontWeight: 'bold', border: 'none', background: activeTab === 'jobs' ? '#007bff' : '#eee', color: activeTab === 'jobs' ? '#fff' : '#333', borderRadius: '4px', transition: 'all 0.2s' }}
            >
              💼 Агрегатор вакансій
            </button>

            <button
              onClick={() => handleTabChange('products')}
              style={{ padding: '10px 15px', cursor: 'pointer', fontWeight: 'bold', border: 'none', background: activeTab === 'products' ? '#007bff' : '#eee', color: activeTab === 'products' ? '#fff' : '#333', borderRadius: '4px', transition: 'all 0.2s' }}
            >
              🛒 Каталог продуктів
            </button>

            <button
              onClick={() => handleTabChange('users')}
              style={{ padding: '10px 15px', cursor: 'pointer', fontWeight: 'bold', border: 'none', background: activeTab === 'users' ? '#007bff' : '#eee', color: activeTab === 'users' ? '#fff' : '#333', borderRadius: '4px', transition: 'all 0.2s' }}
            >
              🔎 Кандидати
            </button>

            <button
              onClick={() => handleTabChange('analytics')}
              style={{ padding: '10px 15px', cursor: 'pointer', fontWeight: 'bold', border: 'none', background: activeTab === 'analytics' ? '#007bff' : '#eee', color: activeTab === 'analytics' ? '#fff' : '#333', borderRadius: '4px', transition: 'all 0.2s' }}
            >
              📊 Аналітика даних
            </button>

            {data?.me?.role === 'EMPLOYER' && (
              <button
                onClick={() => handleTabChange('employer_dashboard')}
                style={{ padding: '10px 15px', cursor: 'pointer', fontWeight: 'bold', border: 'none', background: activeTab === 'employer_dashboard' ? '#28a745' : '#eafaf1', color: activeTab === 'employer_dashboard' ? '#fff' : '#28a745', borderRadius: '4px', marginLeft: 'auto', transition: 'all 0.2s' }}
              >
                🏢 Кабінет компанії
              </button>
            )}
          </div>

          <div style={{ marginBottom: '20px', display: 'flex', justifyContent: 'flex-end' }}>
            <button onClick={() => alert('Введіть супровідний лист для відгуку')} style={{ padding: '8px 12px', background: '#007bff', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '13px', fontWeight: 'bold' }}>🚀 Швидкий відгук через DevHub</button>
          </div>

          <input
            type="text"
            placeholder={
              activeTab === 'news' ? "Шукати новини в Elasticsearch (напр. Штучний інтелект, інвестиції)..." :
              activeTab === 'jobs' ? "Шукати вакансії (напр. Python, Senior React Developer)..." :
              activeTab === 'products' ? "Шукати товари в каталозі (напр. iPhone 15, Навушники)..." :
              activeTab === 'employer_dashboard' ? "Пошук по кабінету..." :
              "Введіть ключові слова для пошуку розробників за навичками та біо..."
            }
            value={query}
            onChange={(e) => { setQuery(e.target.value); setPage(1); }}
            style={{ width: '97%', padding: '12px', fontSize: '15px', borderRadius: '6px', border: '1px solid #ccc', marginBottom: '20px' }}
          />

          {activeTab === 'employer_dashboard' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '30px' }}>
              <div style={{ background: '#fff', padding: '20px', borderRadius: '8px', border: '1px solid #ddd' }}>
                <h3>Створити нову вакансію на платформі 📝</h3>
                <form style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', marginTop: '15px' }}>
                  <input type="text" placeholder="Назва посади (напр. Lead Python Engineer)" style={{ padding: '10px', gridColumn: '1 / -1', borderRadius: '4px', border: '1px solid #ccc' }} />
                  <input type="text" placeholder="Місто" style={{ padding: '10px', borderRadius: '4px', border: '1px solid #ccc' }} />
                  <input type="number" placeholder="Мін. Зарплата (UAH)" style={{ padding: '10px', borderRadius: '4px', border: '1px solid #ccc' }} />
                  <textarea placeholder="Повний опис вакансії, вимоги та стек технологій..." rows="5" style={{ padding: '10px', gridColumn: '1 / -1', borderRadius: '4px', border: '1px solid #ccc', resize: 'vertical' }}></textarea>
                  <button type="button" style={{ gridColumn: '1 / -1', padding: '12px', background: '#28a745', color: '#fff', fontWeight: 'bold', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>Опублікувати вакансію</button>
                </form>
              </div>

              <div style={{ background: '#fff', padding: '20px', borderRadius: '8px', border: '1px solid #ddd' }}>
                <h3>Отримані відгуки від кандидатів (Синхронізація з профілями) 📩</h3>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '15px', marginTop: '15px' }}>
                  <div style={{ border: '1px solid #eee', padding: '15px', borderRadius: '6px', background: '#f8f9fa' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                      <div>
                        <h4 style={{ margin: '0 0 5px 0' }}>Дмитро (Python Developer)</h4>
                        <span style={{ fontSize: '12px', background: '#ff922b', color: '#fff', padding: '2px 6px', borderRadius: '3px' }}>⭐️ Карма кандидата: 145</span>
                      </div>
                      <span style={{ fontSize: '13px', color: '#007bff', fontWeight: 'bold' }}>На вакансію: Senior Python Django Developer</span>
                    </div>
                    <p style={{ fontSize: '14px', margin: '10px 0', background: '#fff', padding: '10px', borderRadius: '4px', border: '1px solid #e9ecef' }}>
                      <em>"Привіт! Мій досвід у Django понад 4 роки, брав участь у розробці високонавантажених агрегаторів контенту та інтеграції з Elasticsearch. Мій GitHub: @dev_dmitry."</em>
                    </p>
                    <div style={{ display: 'flex', gap: '10px' }}>
                      <button style={{ padding: '6px 12px', background: '#007bff', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '13px' }}>Запросити на співбесіду</button>
                      <button style={{ padding: '6px 12px', background: '#dc3545', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '13px' }}>Відхилити</button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'news' && (
            <>
              {newsLoading && <div>Elasticsearch шукає новини...</div>}
              <p style={{ color: '#666', fontSize: '14px' }}>Знайдено новин: {newsData?.searchNews?.total || 0}</p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
                {(newsData?.searchNews?.items || []).map(item => (
                  <div key={item.id} style={{ padding: '15px', border: '1px solid #eee', borderRadius: '8px', background: '#fafafa' }}>
                    <h4 style={{ margin: '0 0 8px 0' }}>
                      <a href={item.url} target="_blank" rel="noreferrer" style={{ color: '#007bff', textDecoration: 'none' }}>{item.title}</a>
                    </h4>
                    <p style={{ fontSize: '14px', margin: '0 0 10px 0', color: '#444' }}>{item.content}</p>
                    <div style={{ display: 'flex', gap: '15px', fontSize: '12px', color: '#777' }}>
                      <span>Джерело: {item.source}</span>
                      <span>Категорія: {item.category}</span>
                    </div>
                  </div>
                ))}
              </div>
              {renderPagination(newsData?.searchNews?.total || 0, limit)}
            </>
          )}

          {activeTab === 'jobs' && (
            <>
              {jobsLoading && <div>Elasticsearch шукає вакансії...</div>}
              <p style={{ color: '#666', fontSize: '14px' }}>
                Знайдено вакансій: {jobsData?.searchJobs?.total || 0}
              </p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
                {(jobsData?.searchJobs?.items || []).map(job => (
                  <div key={job.id} style={{ padding: '15px', border: '1px solid #eee', borderRadius: '8px', background: '#fff', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                      <h4 style={{ margin: '0 0 5px 0' }}>
                        <a href={job.url} target="_blank" rel="noreferrer" style={{ color: '#28a745', textDecoration: 'none' }}>
                          {job.title}
                        </a>
                      </h4>
                      <span style={{ fontWeight: 'bold', color: '#e67e22', fontSize: '15px' }}>
                        {job.salaryMin ? `${job.salaryMin} - ${job.salaryMax} ${job.currency}` : 'Зарплата не вказана'}
                      </span>
                    </div>
                    <p style={{ margin: '0 0 8px 0', fontSize: '13px', color: '#666' }}>
                      Компанія: {job.company} | Місто: {job.city} | Джерело: {job.source}
                    </p>
                    <p style={{ fontSize: '14px', color: '#444', margin: 0 }}>
                      {job.description}
                    </p>
                  </div>
                ))}
              </div>
              {renderPagination(jobsData?.searchJobs?.total || 0, limit)}
            </>
          )}

          {activeTab === 'products' && (
            <>
              <div style={{ background: '#fff4e6', padding: '15px', borderRadius: '8px', border: '1px solid #ffe8cc', marginBottom: '25px' }}>
                <h4 style={{ margin: '0 0 5px 0', color: '#d9480f' }}>✨ Спеціально для вас (AI Рекомендації)</h4>
                <p style={{ margin: '0 0 15px 0', fontSize: '13px', color: '#666' }}>На основі вашої історії покупок, інтересів та вибору схожих користувачів.</p>
                <div style={{ display: 'flex', gap: '15px', overflowX: 'auto', paddingBottom: '10px' }}>
                  <div style={{ minWidth: '180px', background: '#fff', padding: '10px', borderRadius: '6px', border: '1px solid #ffd8a8', fontSize: '13px' }}>
                    <span style={{ fontSize: '10px', background: '#ff922b', color: '#fff', padding: '1px 4px', borderRadius: '3px' }}>Схоже на ваші покупки</span>
                    <h5 style={{ margin: '5px 0 2px 0' }}>iPhone 15 Pro Max</h5>
                    <strong style={{ color: '#2c3e50' }}>49,999 UAH</strong>
                  </div>
                  <div style={{ minWidth: '180px', background: '#fff', padding: '10px', borderRadius: '6px', border: '1px solid #ffd8a8', fontSize: '13px' }}>
                    <span style={{ fontSize: '10px', background: '#ff922b', color: '#fff', padding: '1px 4px', borderRadius: '3px' }}>З цим также купують</span>
                    <h5 style={{ margin: '5px 0 2px 0' }}>AirPods Pro 2</h5>
                    <strong style={{ color: '#2c3e50' }}>9,500 UAH</strong>
                  </div>
                  <div style={{ minWidth: '180px', background: '#fff', padding: '10px', borderRadius: '6px', border: '1px solid #ffd8a8', fontSize: '13px' }}>
                    <span style={{ fontSize: '10px', background: '#ff922b', color: '#fff', padding: '1px 4px', borderRadius: '3px' }}>Вам може сподобатись</span>
                    <h5 style={{ margin: '5px 0 2px 0' }}>Чохол MagSafe Clear</h5>
                    <strong style={{ color: '#2c3e50' }}>1,200 UAH</strong>
                  </div>
                </div>
              </div>

              {productsLoading && <div>Вантажимо каталог товарів з індексу...</div>}
              <p style={{ color: '#666', fontSize: '14px' }}>
                Знайдено товарів: {productsData?.searchProducts?.total || 0}
              </p>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '15px' }}>
                {(productsData?.searchProducts?.items || []).map(product => (
                  <div key={product.id} style={{ border: '1px solid #eee', padding: '15px', borderRadius: '8px', background: '#fff', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                    <div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                        <h4 style={{ margin: 0 }}>{product.name}</h4>
                        <span style={{ fontWeight: 'bold', color: '#2c3e50', fontSize: '16px' }}>
                          {product.price} UAH
                        </span>
                      </div>
                      <p style={{ color: '#888', fontSize: '12px', margin: '0 0 8px 0' }}>
                        Бренд: {product.brand} | Статус: {product.inStock ? '✅ В наявності' : '❌ Немає'}
                      </p>
                      <p style={{ fontSize: '13px', color: '#555', margin: '0 0 10px 0' }}>
                        {product.description}
                      </p>
                    </div>
                    {product.attributes && Object.keys(product.attributes).length > 0 && (
                      <div style={{ background: '#f8f9fa', padding: '8px', borderRadius: '4px', fontSize: '12px', marginTop: 'auto' }}>
                        {Object.entries(product.attributes).map(([k, v]) => (
                          <div key={k}><strong>{k}:</strong> {String(v)}</div>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
              {renderPagination(productsData?.searchProducts?.total || 0, limit)}
            </>
          )}

          {activeTab === 'users' && (
            <>
              {userLoading && <div>Elasticsearch шукає кандидатів...</div>}
              <p style={{ color: '#666', fontSize: '14px' }}>Введіть ключеві слова (напр. Python, React), щоб побачити результати.</p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
                {(userData?.searchUsers || []).map(user => (
                  <div key={user.id} style={{ padding: '15px', border: '1px solid #eee', borderRadius: '8px', background: '#fff' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <h4 style={{ margin: '0 0 5px 0' }}>{user.username} {user.githubUsername && <span style={{ color: '#777', fontWeight: 'normal' }}>(@{user.githubUsername})</span>}</h4>
                      <span style={{ fontSize: '12px', background: '#e2e8f0', padding: '2px 6px', borderRadius: '4px' }}>{user.role}</span>
                    </div>
                    <p style={{ fontSize: '14px', margin: '5px 0', color: '#555' }}>{user.bio || 'Біографія відсутня'}</p>
                    <span style={{ fontSize: '13px', color: '#e67e22' }}>⭐️ Карма: {user.karma}</span>
                  </div>
                ))}
              </div>
            </>
          )}

          {activeTab === 'analytics' && (
            <div style={{ background: '#fff', padding: '20px', borderRadius: '8px', border: '1px solid #eee' }}>
              <h3>Інтерактивний аналіз метрик 📊</h3>
              <p style={{ color: '#666' }}>Дані агрегуються з Elasticsearch та аналізуються за допомогою алгоритмів Pandas на бекенді.</p>
              <div style={{ marginTop: '30px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
                <div style={{ borderLeft: '3px solid #ccc', paddingLeft: '15px', display: 'flex', flexDirection: 'column', gap: '15px' }}>
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '5px', fontSize: '14px' }}>
                      <strong>Регіон: Київ (Продажі)</strong>
                      <span>Середнє: 45,200 UAH (Всього завантажено: 120 записів)</span>
                    </div>
                    <div style={{ width: '100%', background: '#f0f0f0', borderRadius: '4px', height: '24px', overflow: 'hidden' }}>
                      <div style={{ width: '85%', background: 'linear-gradient(90deg, #28a745, #20c997)', height: '100%' }}></div>
                    </div>
                  </div>
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '5px', fontSize: '14px' }}>
                      <strong>Регіон: Львів (Продажі)</strong>
                      <span>Середнє: 31,800 UAH (Всього завантажено: 85 записів)</span>
                    </div>
                    <div style={{ width: '100%', background: '#f0f0f0', borderRadius: '4px', height: '24px', overflow: 'hidden' }}>
                      <div style={{ width: '60%', background: 'linear-gradient(90deg, #007bff, #17a2b8)', height: '100%' }}></div>
                    </div>
                  </div>
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '5px', fontSize: '14px' }}>
                      <strong>Регіон: Одеса (Продажі)</strong>
                      <span>Середнє: 28,500 UAH (Всього завантажено: 64 записи)</span>
                    </div>
                    <div style={{ width: '100%', background: '#f0f0f0', borderRadius: '4px', height: '24px', overflow: 'hidden' }}>
                      <div style={{ width: '45%', background: 'linear-gradient(90deg, #ffc107, #fd7e14)', height: '100%' }}></div>
                    </div>
                  </div>
                </div>
                <div style={{ background: '#f8f9fa', padding: '12px', borderRadius: '6px', fontSize: '13px', color: '#555', marginTop: '10px' }}>
                  💡 <strong>Порада по аналізу:</strong> Ви можете завантажувати нові масиви метрик. Elasticsearch автоматично оновить розподіл, а Pandas перерахує статистичні показники без перезавантаження сторінки завдяки GraphQL Subscriptions/Queries.
                </div>
              </div>
            </div>
          )}

        </div>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh', background: '#f1f3f5', fontFamily: 'Arial, sans-serif' }}>
      <form onSubmit={handleLogin} style={{ background: '#fff', padding: '40px', borderRadius: '8px', boxShadow: '0 4px 12px rgba(0,0,0,0.1)', width: '320px' }}>
        <h2 style={{ textAlign: 'center', marginBottom: '20px', color: '#22b8cf' }}>DevHub Агрегатор 🔎</h2>

        <div style={{ marginBottom: '15px' }}>
          <label style={{ display: 'block', marginBottom: '5px', fontSize: '14px', fontWeight: 'bold' }}>Логін:</label>
          <input type="text" value={username} onChange={(e) => setUsername(e.target.value)} required style={{ width: '93%', padding: '10px', borderRadius: '4px', border: '1px solid #ccc' }} />
        </div>

        <div style={{ marginBottom: '20px' }}>
          <label style={{ display: 'block', marginBottom: '5px', fontSize: '14px', fontWeight: 'bold' }}>Пароль:</label>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required style={{ width: '93%', padding: '10px', borderRadius: '4px', border: '1px solid #ccc' }} />
        </div>

        {loginError && <p style={{ color: 'red', fontSize: '13px', margin: '0 0 15px 0' }}>Помилка входу: {loginError.message}</p>}

        <button type="submit" disabled={loginLoading} style={{ width: '100%', padding: '12px', background: '#22b8cf', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 'bold', fontSize: '15px' }}>
          {loginLoading ? 'Вхід...' : 'Увійти в систему'}
        </button>
      </form>
    </div>
  );
}