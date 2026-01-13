import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { tenantService } from '../services/api';

const RegisterTenant = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    name: '',
    type: 'enterprise_client',
    subdomain: '',
    domain: '',
    contact_email: '',
    contact_phone: '',
    admin_email: '',
    admin_password: '',
    admin_first_name: '',
    admin_last_name: '',
  });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await tenantService.createTenant(formData);
      setSuccess(true);
      setTimeout(() => {
        navigate('/login');
      }, 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to register organization');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-50 to-secondary-50 py-12 px-4">
      <div className="max-w-2xl w-full space-y-8 bg-white p-10 rounded-xl shadow-2xl">
        <div>
          <h2 className="mt-6 text-center text-3xl font-extrabold text-gray-900">
            Register Your Organization
          </h2>
          <p className="mt-2 text-center text-sm text-gray-600">
            Create a new tenant account for your organization
          </p>
        </div>
        <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded" data-testid="tenant-register-error">
              {error}
            </div>
          )}
          {success && (
            <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded" data-testid="tenant-register-success">
              Organization registered successfully! Redirecting to login...
            </div>
          )}
          
          <div className="space-y-6">
            <div className="border-b pb-4">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Organization Information</h3>
              <div className="space-y-4">
                <div>
                  <label htmlFor="name" className="block text-sm font-medium text-gray-700">
                    Organization Name *
                  </label>
                  <input
                    id="name"
                    name="name"
                    type="text"
                    required
                    data-testid="tenant-name-input"
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                    placeholder="Acme Corporation"
                    value={formData.name}
                    onChange={handleChange}
                  />
                </div>
                <div>
                  <label htmlFor="type" className="block text-sm font-medium text-gray-700">
                    Organization Type *
                  </label>
                  <select
                    id="type"
                    name="type"
                    required
                    data-testid="tenant-type-select"
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 bg-white rounded-lg focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                    value={formData.type}
                    onChange={handleChange}
                  >
                    <option value="enterprise_client">Enterprise Client (Hiring Organization)</option>
                    <option value="staffing_vendor">Staffing Vendor</option>
                    <option value="hybrid">Hybrid (Both)</option>
                  </select>
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label htmlFor="subdomain" className="block text-sm font-medium text-gray-700">
                      Subdomain * (lowercase, no spaces)
                    </label>
                    <input
                      id="subdomain"
                      name="subdomain"
                      type="text"
                      required
                      data-testid="tenant-subdomain-input"
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      placeholder="acme"
                      value={formData.subdomain}
                      onChange={handleChange}
                    />
                  </div>
                  <div>
                    <label htmlFor="domain" className="block text-sm font-medium text-gray-700">
                      Custom Domain (Optional)
                    </label>
                    <input
                      id="domain"
                      name="domain"
                      type="text"
                      data-testid="tenant-domain-input"
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      placeholder="acme.com"
                      value={formData.domain}
                      onChange={handleChange}
                    />
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label htmlFor="contact_email" className="block text-sm font-medium text-gray-700">
                      Contact Email *
                    </label>
                    <input
                      id="contact_email"
                      name="contact_email"
                      type="email"
                      required
                      data-testid="tenant-contact-email-input"
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      placeholder="contact@acme.com"
                      value={formData.contact_email}
                      onChange={handleChange}
                    />
                  </div>
                  <div>
                    <label htmlFor="contact_phone" className="block text-sm font-medium text-gray-700">
                      Contact Phone (Optional)
                    </label>
                    <input
                      id="contact_phone"
                      name="contact_phone"
                      type="tel"
                      data-testid="tenant-contact-phone-input"
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      placeholder="+1 (555) 123-4567"
                      value={formData.contact_phone}
                      onChange={handleChange}
                    />
                  </div>
                </div>
              </div>
            </div>

            <div>
              <h3 className="text-lg font-medium text-gray-900 mb-4">Admin User Information</h3>
              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label htmlFor="admin_first_name" className="block text-sm font-medium text-gray-700">
                      Admin First Name *
                    </label>
                    <input
                      id="admin_first_name"
                      name="admin_first_name"
                      type="text"
                      required
                      data-testid="admin-firstname-input"
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      placeholder="John"
                      value={formData.admin_first_name}
                      onChange={handleChange}
                    />
                  </div>
                  <div>
                    <label htmlFor="admin_last_name" className="block text-sm font-medium text-gray-700">
                      Admin Last Name *
                    </label>
                    <input
                      id="admin_last_name"
                      name="admin_last_name"
                      type="text"
                      required
                      data-testid="admin-lastname-input"
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                      placeholder="Doe"
                      value={formData.admin_last_name}
                      onChange={handleChange}
                    />
                  </div>
                </div>
                <div>
                  <label htmlFor="admin_email" className="block text-sm font-medium text-gray-700">
                    Admin Email *
                  </label>
                  <input
                    id="admin_email"
                    name="admin_email"
                    type="email"
                    required
                    data-testid="admin-email-input"
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                    placeholder="admin@acme.com"
                    value={formData.admin_email}
                    onChange={handleChange}
                  />
                </div>
                <div>
                  <label htmlFor="admin_password" className="block text-sm font-medium text-gray-700">
                    Admin Password *
                  </label>
                  <input
                    id="admin_password"
                    name="admin_password"
                    type="password"
                    required
                    data-testid="admin-password-input"
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                    placeholder="Strong password"
                    value={formData.admin_password}
                    onChange={handleChange}
                  />
                </div>
              </div>
            </div>
          </div>

          <div>
            <button
              type="submit"
              disabled={loading || success}
              data-testid="tenant-register-submit-button"
              className="group relative w-full flex justify-center py-3 px-4 border border-transparent text-sm font-medium rounded-lg text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Registering...' : 'Register Organization'}
            </button>
          </div>

          <div className="text-center">
            <Link to="/login" className="font-medium text-primary-600 hover:text-primary-500">
              Already have an account? Sign in
            </Link>
          </div>
        </form>
      </div>
    </div>
  );
};

export default RegisterTenant;
